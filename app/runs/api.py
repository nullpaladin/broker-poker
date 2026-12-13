from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework.authentication import BaseAuthentication, SessionAuthentication
from rest_framework.response import Response
from rest_framework.views import APIView

from app.runs import livecapture, worker
from app.runs.models import CaptchaSession, ScraperRun, SiteRunStatus


class CsrfProtected(BaseAuthentication):
    """DRF views are csrf_exempt and there are no users here, so enforce Django's CSRF check
    explicitly on unsafe methods — otherwise any website open in the browser could POST to the
    local API (answer a CAPTCHA prompt, cancel a run)."""

    def authenticate(self, request):
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            SessionAuthentication().enforce_csrf(request)
        return None


def body(request) -> dict:
    """The JSON body as a dict; anything else (array, string, empty) counts as no fields."""
    data = request.data
    return data if isinstance(data, dict) else {}


def site_dict(site: SiteRunStatus, waiting: dict | None = None) -> dict:
    """``waiting``: {site id: its waiting CaptchaSession}, fetched once per request (None = look it up here)."""
    session = waiting.get(site.id) if waiting is not None else site.captchas.filter(status="waiting").first()
    return {
        "id": site.id,
        "slug": site.slug,
        "name": site.display_name,
        "status": site.status,
        "note": site.note,
        "warnings": site.warnings,
        "needs_human": site.needs_human,
        "rights": site.rights_used,
        "fields": site.fields_available,
        "screenshots": site.screenshots,
        "log_tail": site.log_tail,
        "updated_at": site.updated_at.isoformat(),
        "selected": site.selected,
        "duplicate": site.duplicate,
        "live": livecapture.port_for(site.id) is not None,
        "captcha": {"id": session.id, "kind": session.kind, "prompt": session.prompt} if session else None,
    }


def counts(run: ScraperRun) -> dict:
    totals = {status: 0 for status, _ in SiteRunStatus.STATUS}
    totals["deselected"] = 0
    for status, selected in run.sites.values_list("status", "selected"):
        if status == "pending" and not selected:
            totals["deselected"] += 1
        else:
            totals[status] += 1
    totals["total"] = sum(totals.values())
    return totals


class RunStatus(APIView):
    def get(self, request, run_id):
        run = get_object_or_404(ScraperRun, pk=run_id)
        changed = run.sites.all()
        since = parse_datetime(request.query_params.get("since", ""))
        if since:
            changed = changed.filter(updated_at__gt=since)
        waiting = {}
        for session in CaptchaSession.objects.filter(site_run__run=run, status="waiting").order_by("id"):
            waiting.setdefault(session.site_run_id, session)
        needs_user = run.sites.filter(status="waiting_captcha").first()
        watch = next(
            (
                site
                for site in run.sites.filter(status__in=["waiting_captcha", "in_progress"])
                if livecapture.port_for(site.id) is not None
            ),
            None,
        )
        return Response(
            {
                "watch": {"id": watch.id, "name": watch.display_name} if watch else None,
                "run": {
                    "id": run.id,
                    "status": run.status,
                    "dry_run": run.dry_run,
                    "show_scraper": run.show_scraper,
                    "pause_requested": run.pause_requested,
                    "pause_note": run.pause_note,
                },
                "counts": counts(run),
                "sites": [site_dict(site, waiting) for site in changed],
                "waiting": site_dict(needs_user, waiting) if needs_user else None,
            }
        )


class CaptchaAnswer(APIView):
    authentication_classes = [CsrfProtected]

    """The "Continue" button: hands the user's answer to the scraper that is paused at ``input()``."""

    def post(self, request, run_id, captcha_id):
        # Filtering on the run as well stops an id from one run being used through another run's URL.
        session = get_object_or_404(CaptchaSession, pk=captcha_id, site_run__run_id=run_id)
        # The worker may already have timed the wait out, or a second tab / double click answered it. A late
        # answer must not overwrite that outcome.
        if session.status != "waiting":
            return Response({"error": "already handled"}, status=409)
        raw = body(request).get("answer", "")
        # The body is arbitrary JSON; anything but a string would break the line written to the scraper.
        if not isinstance(raw, str):
            return Response({"error": "answer must be text"}, status=400)
        answer = raw[:255]  # the size of CaptchaSession.answer
        # "text" means the scraper asked for a code; "continue" only waits for the button, so "" is fine there.
        if session.kind == "text" and not answer.strip():
            return Response({"error": "An answer is required."}, status=400)
        session.answer, session.status = answer, "answered"
        session.save(update_fields=["answer", "status"])  # the worker is polling this row
        return Response({"ok": True})


def _live_port(run_id, site_id):
    """(port, None) for a site that is running right now in a browser we can reach, else (None, Response)."""
    site = get_object_or_404(SiteRunStatus, pk=site_id, run_id=run_id)
    port = livecapture.port_for(site.id)
    if port is None or site.status not in ("in_progress", "waiting_captcha"):
        return None, Response({"error": "no live view for this site right now"}, status=404)
    return port, site


class SiteView(APIView):
    """A picture of the scraper's browser: the CAPTCHA box if there is one, else the whole page (?full=1).
    ?h=<hash of the frame you have> skips resending an unchanged image."""

    def get(self, request, run_id, site_id):
        port, site = _live_port(run_id, site_id)
        if port is None:
            return site
        # Until the scraper itself asks for a human (status waiting_captcha) this is a plain read-only view of the
        # whole page: it must not jump to a CAPTCHA the scraper has not finished getting to.
        full = request.query_params.get("full") == "1" or site.status != "waiting_captcha"
        try:
            return Response(
                livecapture.encode_jpeg_response(
                    livecapture.snapshot(port, full=full, known=request.query_params.get("h", ""))
                )
            )
        except livecapture.LiveViewError as error:
            return Response({"error": str(error)}, status=502)


class SiteInput(APIView):
    """Replay a click / key press / pasted text / scroll from the run page into that browser."""

    authentication_classes = [CsrfProtected]

    def post(self, request, run_id, site_id):
        port, site = _live_port(run_id, site_id)
        if port is None:
            return site
        if site.status != "waiting_captcha":  # clicking mid-run would disturb the scraper that is still typing
            return Response({"error": "the scraper is still working; you can type once it asks for you"}, status=409)
        try:
            livecapture.send_input(port, body(request))
        except livecapture.LiveViewError as error:
            return Response({"error": str(error) or "bad input"}, status=502)
        except (KeyError, TypeError, ValueError) as error:
            return Response({"error": str(error) or "bad input"}, status=400)
        return Response({"ok": True})


class LiveToggle(APIView):
    """Turn the live view on/off for the sites that start from now on."""

    authentication_classes = [CsrfProtected]

    def post(self, request, run_id):
        run = get_object_or_404(ScraperRun, pk=run_id)
        run.show_scraper = body(request).get("on") is True
        run.save(update_fields=["show_scraper"])
        return Response({"ok": True, "show_scraper": run.show_scraper})


class SiteSkip(APIView):
    """Debug runs only: drop the scraper that is running right now (to make scraper development easier)."""

    authentication_classes = [CsrfProtected]

    def post(self, request, run_id, site_id):
        run = get_object_or_404(ScraperRun, pk=run_id)
        site = get_object_or_404(SiteRunStatus, pk=site_id, run=run)
        if not run.show_scraper:
            return Response({"error": "skipping a running site is a debug option"}, status=409)
        if site.status not in ("in_progress", "waiting_captcha"):
            return Response({"error": "that site is not running"}, status=409)
        SiteRunStatus.objects.filter(pk=site.pk).update(skip_requested=True)
        return Response({"ok": True})


class SiteSelect(APIView):
    """Select / deselect a pending site. Only while the run is not running: before it starts or when paused."""

    authentication_classes = [CsrfProtected]

    def post(self, request, run_id, site_id):
        run = get_object_or_404(ScraperRun, pk=run_id)
        site = get_object_or_404(SiteRunStatus, pk=site_id, run=run)
        if run.status not in ("paused", "pending") or site.status != "pending":
            return Response({"error": "sites can only be changed while the run is paused"}, status=409)
        site.selected = body(request).get("selected") is True
        site.note = worker.ALREADY_SENT_NOTE if site.duplicate and not site.selected else ""
        site.save(update_fields=["selected", "note", "updated_at"])
        return Response({"ok": True, "selected": site.selected})


class CaptchaGiveUp(APIView):
    """ "Cannot complete": stop this site (its scraper is ended, the site is marked failed) and go on to the next."""

    authentication_classes = [CsrfProtected]

    def post(self, request, run_id, captcha_id):
        session = get_object_or_404(CaptchaSession, pk=captcha_id, site_run__run_id=run_id)
        if session.status != "waiting":
            return Response({"error": "already handled"}, status=409)
        session.status = "gave_up"
        session.save(update_fields=["status"])
        return Response({"ok": True})


class CancelRun(APIView):
    authentication_classes = [CsrfProtected]

    def post(self, request, run_id):
        ScraperRun.objects.filter(pk=run_id).update(cancel_requested=True)
        # A paused run has no worker thread to notice, so close it here.
        if ScraperRun.objects.filter(pk=run_id, status="paused").update(status="cancelled", finished_at=timezone.now()):
            SiteRunStatus.objects.filter(run_id=run_id, status="pending").update(
                status="skipped", note="Run cancelled.", updated_at=timezone.now()
            )
        return Response({"ok": True})


class AbandonRun(APIView):
    """Stop now and close the run (unlike pause, there is no coming back to it)."""

    authentication_classes = [CsrfProtected]

    def post(self, request, run_id):
        get_object_or_404(ScraperRun, pk=run_id)
        worker.abandon_run(run_id)
        return Response({"ok": True})


class PauseRun(APIView):
    authentication_classes = [CsrfProtected]

    def post(self, request, run_id):
        try:
            pause = body(request).get("pause", True) is not False
        except Exception:  # no/non-JSON body means a plain "pause"
            pause = True
        worker.pause_run(run_id, pause)
        return Response({"ok": True})


class ResumeRun(APIView):
    authentication_classes = [CsrfProtected]

    def post(self, request, run_id):
        if not worker.resume_run(run_id):
            return Response({"error": "This run is not paused."}, status=409)
        return Response({"ok": True})
