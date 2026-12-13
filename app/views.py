import os
from datetime import timedelta

from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from app import config, paths
from app.emails import helper as emails
from app.exports import bundle
from app.profiles.env_mapping import RIGHT_KEYS, RIGHTS, advertising_ids, find_chromium, import_dotenv, provided_fields
from app.profiles.forms import STEP_KEYS, STEPS
from app.profiles.models import Profile
from app.runs import debuglog, worker
from app.runs.models import ScraperRun, SiteRunStatus
from app.scrapers import registry
from app.submissions.models import SubmittedRequest
from src.state_privacy_request_factory.state_privacy_data import state_has_privacy_law

REPO_ENV = paths.REPO_ROOT / ".env"


def _active_run():
    return ScraperRun.objects.filter(status__in=["running", "paused"]).order_by("-id").first()


def welcome(request):
    developer_mode = bool(os.environ.get("BROKER_POKER_DEV"))
    return render(
        request,
        "welcome.html",
        {
            "profile": Profile.current(),
            "active_run": _active_run(),
            "env_available": developer_mode and REPO_ENV.exists(),
            "dev": developer_mode,
        },
    )


def step(request, key):
    if key not in STEP_KEYS:
        raise Http404
    step_index = STEP_KEYS.index(key)
    is_last_step = step_index == len(STEPS) - 1
    _, title, form_class = STEPS[step_index]
    profile = Profile.current()
    data = profile.data
    initial = {
        **data,
        "rights": (
            profile.active_rights()
            if profile.rights or profile.complete
            else ["access", "opt_out", "list_of_third_parties"]
        ),
        "captcha_mode": profile.captcha_mode,
        "twocaptcha_api_key": profile.twocaptcha_key,
    }
    posted_ids = None
    if request.method == "POST":
        posted_ids = advertising_ids({"ADVERTISING_IDS": request.POST.getlist("ADVERTISING_IDS")})
        form = form_class(request.POST)
        if form.is_valid():
            cleaned_data = form.cleaned_data
            if key == "rights":
                profile.rights = [right for right in RIGHT_KEYS if right in cleaned_data["rights"]]
                profile.delete_enabled = "delete" in profile.rights
            elif key == "captcha":
                mode = cleaned_data["captcha_mode"]
                profile.captcha_mode = mode
                profile.twocaptcha_key = cleaned_data["twocaptcha_api_key"] if mode == "2captcha" else ""
            else:
                data.update({name: (value or "").strip() for name, value in cleaned_data.items()})
                if key == "optional":
                    data["ADVERTISING_IDS"] = posted_ids
                profile.data = data
            if is_last_step:
                profile.complete = True
            profile.save()  # saved after every step so closing the app loses nothing
            if is_last_step:
                return redirect("summary")
            return redirect("step", key=STEP_KEYS[step_index + 1])
    else:
        form = form_class(initial=initial)
    state = data.get("STATE", "")
    id_rows = None  # the advertising ID inputs, shown only on the optional step
    if key == "optional":
        id_rows = (posted_ids if posted_ids is not None else advertising_ids(data)) or [""]
    return render(
        request,
        "step.html",
        {
            "form": form,
            "title": title,
            "key": key,
            "n": step_index + 1,
            "total": len(STEPS),
            "prev": STEP_KEYS[step_index - 1] if step_index else None,
            "no_law_warning": key == "rights" and bool(state) and not state_has_privacy_law(state),
            "state": state,
            "advertising_ids": id_rows,
        },
    )


def _site_rows(profile):
    infos = registry.all_scrapers()
    sent = set(SubmittedRequest.objects.values_list("slug", flat=True))
    rows = []
    for info in infos:
        reason = worker.skip_reason(info, profile.active_rights(), profile.captcha_mode)
        rows.append({"info": info, "skipped": bool(reason), "reason": reason, "duplicate": info.slug in sent})
    rows.sort(key=lambda row: (row["skipped"], not row["info"].needs_human, row["info"].slug))
    return rows


def summary(request):
    profile = Profile.current()
    if not profile.complete:
        return redirect("step", key="identity")
    data = profile.data
    if request.method == "POST":
        dry_run = request.POST.get("mode") != "live"
        if not dry_run and request.POST.get("confirm_live") != "on":
            return redirect("summary")
        active = _active_run()
        if active:  # one run at a time: a double click / reload must not start a second browser fleet
            return redirect("run", run_id=active.id)
        only = [slug.strip() for slug in request.POST.get("only", "").split(",") if slug.strip()] or None
        selected = request.POST.getlist("site") if request.POST.get("site_list") else None
        run = worker.create_run(
            profile,
            dry_run=dry_run,
            only_slugs=only,
            selected_slugs=selected,
            show_scraper=request.POST.get("show_scraper") == "on",
            debug_solve=request.POST.get("debug_solve") == "on",
        )
        worker.start_run(run.id)
        return redirect("run", run_id=run.id)
    rows = _site_rows(profile)
    rights = profile.active_rights()
    state = data.get("STATE", "")
    return render(
        request,
        "summary.html",
        {
            "profile": profile,
            "data": data,
            "rows": rows,
            "rights_text": ", ".join(label.replace("Right to ", "") for key, _, label, _ in RIGHTS if key in rights),
            "n_run": sum(not row["skipped"] and not row["duplicate"] for row in rows),
            "n_skip": sum(row["skipped"] for row in rows),
            "n_human": sum(1 for row in rows if not row["skipped"] and row["info"].needs_human),
            "email_batches": [
                {"n": number, "to": ", ".join(batch), "count": len(batch), "mailto": emails.mailto(batch, data)}
                for number, batch in enumerate(emails.batches(), start=1)
            ],
            "email_subject": emails.subject(data),
            "email_body": emails.body(data, rights),
            "no_law": not state_has_privacy_law(state),
            "dev": bool(os.environ.get("BROKER_POKER_DEV")),
            "fields": provided_fields(data),
            "previous_runs": ScraperRun.objects.order_by("-id")[:5],
        },
    )


@ensure_csrf_cookie
def run_page(request, run_id):
    run = get_object_or_404(ScraperRun, pk=run_id)
    if run.status in ("complete", "cancelled") and request.GET.get("live") != "1":
        return redirect("done", run_id=run.id)
    return render(request, "run.html", {"run": run, "sites": run.sites.all()})


def done(request, run_id):
    run = get_object_or_404(ScraperRun, pk=run_id)
    sites = list(run.sites.all())
    totals = {status: sum(site.status == status for site in sites) for status in ("completed", "failed", "skipped")}
    return render(request, "done.html", {"run": run, "sites": sites, "totals": totals, "total": len(sites)})


def screenshot(request, run_id, slug, name):
    base = (paths.runs_dir() / f"run_{run_id}" / slug).resolve()
    target = (base / name).resolve()
    if base not in target.parents or target.suffix != ".png" or not target.is_file():
        raise Http404
    return FileResponse(open(target, "rb"), content_type="image/png")


def reminders(request, run_id):
    run = get_object_or_404(ScraperRun, pk=run_id)
    months = 12 if request.GET.get("months") == "12" else 6
    when = (timezone.now() + timedelta(days=30 * months)).strftime("%Y%m%d")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Broker Poker//EN"]
    # Only sites where opt-out AND delete weren't both completed need a follow-up.
    for site in run.sites.exclude(status="skipped", note__startswith="Already"):
        if run.dry_run or site.status != "completed" or "delete" not in (site.rights_used or []):
            lines += [
                "BEGIN:VEVENT",
                f"UID:broker-poker-{run.id}-{site.slug}@broker-poker",
                f"DTSTAMP:{timezone.now():%Y%m%dT%H%M%SZ}",
                f"DTSTART;VALUE=DATE:{when}",
                f"SUMMARY:Follow up with {site.display_name} (privacy request)",
                "END:VEVENT",
            ]
    lines.append("END:VCALENDAR")
    # iCalendar requires CRLF line endings on every operating system (RFC 5545 section 3.1), so this must not
    # follow the local OS: calendar apps may reject a file with bare LF.
    response = HttpResponse("\r\n".join(lines) + "\r\n", content_type="text/calendar")
    response["Content-Disposition"] = f'attachment; filename="broker-poker-{months}mo.ics"'
    return response


def _export_logs(run_id):
    """(run id, {name: bytes}) of the debug logs to bundle. Developer mode only; with no run given, the latest."""
    if not os.environ.get("BROKER_POKER_DEV"):
        return None, None
    if not (run_id and str(run_id).isdigit()):
        latest = ScraperRun.objects.order_by("-id").first()
        run_id = latest.id if latest else None
    if run_id is None:
        return None, None
    return int(run_id), debuglog.read_run_files(int(run_id)) or None


def export_profile(request):
    profile = Profile.current()
    if request.method == "POST":
        password, plaintext = request.POST.get("password", ""), request.POST.get("plaintext") == "on"
        if not plaintext and len(password) < 8:
            return render(
                request,
                "export.html",
                {"error": "Choose a password of at least 8 characters, or select the unencrypted option."},
            )
        run_id = request.POST.get("run_id")
        runs = None
        if run_id:
            runs = [
                {
                    "id": run.id,
                    "dry_run": run.dry_run,
                    "status": run.status,
                    "started": str(run.started_at),
                    "sites": [
                        {
                            "slug": site.slug,
                            "status": site.status,
                            "note": site.note,
                            "rights": site.rights_used,
                            "fields": site.fields_available,
                        }
                        for site in run.sites.all()
                    ],
                }
                for run in ScraperRun.objects.filter(status__in=["complete", "cancelled"])
                if run_id == "all" or str(run.id) == run_id
            ]
        _, logs = _export_logs(run_id)
        blob = bundle.export_bundle(
            {
                "profile": profile.data,
                "settings": {
                    "delete_enabled": profile.delete_enabled,
                    "rights": profile.active_rights(),
                    "captcha_mode": profile.captcha_mode,
                },
            },
            None if plaintext else password,
            runs,
            debug_logs=logs,
        )
        response = HttpResponse(blob, content_type="application/zip")
        response["Content-Disposition"] = 'attachment; filename="broker_poker_export.zip"'
        return response
    run_id = request.GET.get("run")
    log_run, logs = _export_logs(run_id)
    return render(
        request,
        "export.html",
        {
            "run_id": run_id,
            "dev": bool(os.environ.get("BROKER_POKER_DEV")),
            "log_run": log_run,
            "log_count": len(logs or {}),
        },
    )


def import_profile(request):
    context = {}
    if request.method == "POST" and request.FILES.get("file"):
        blob = request.FILES["file"].read(20_000_000)
        try:
            document = bundle.import_bundle(blob, request.POST.get("password") or None)
            if (
                not isinstance(document, dict)
                or not isinstance(document.get("profile"), dict)
                or not isinstance(document.get("settings", {}), dict)
            ):
                raise bundle.BundleError("The export could not be read.")
            profile = Profile.current()
            profile.data = document["profile"]
            settings = document.get("settings", {})
            profile.rights = [right for right in settings.get("rights", []) if right in RIGHT_KEYS]
            profile.delete_enabled = (
                "delete" in profile.rights if profile.rights else bool(settings.get("delete_enabled"))
            )
            profile.captcha_mode = settings.get("captcha_mode", "solve")
            if profile.captcha_mode == "2captcha":  # the API key is never exported
                profile.captcha_mode = "solve"
            profile.complete = True
            profile.save()
            return redirect("summary")
        except (bundle.BundleError, KeyError) as error:
            context["error"] = str(error) if isinstance(error, bundle.BundleError) else "The export is incomplete."
    return render(request, "import.html", context)


@require_POST
def import_env(request):
    if not (REPO_ENV.exists() and os.environ.get("BROKER_POKER_DEV")):
        raise Http404
    profile = Profile.current()
    profile.data = import_dotenv(REPO_ENV)
    profile.complete = True
    profile.save()
    return redirect("summary")


def history(request):
    if request.method == "POST":
        SubmittedRequest.objects.filter(slug=request.POST.get("slug")).delete()
        return redirect("history")
    return render(request, "history.html", {"rows": SubmittedRequest.objects.order_by("slug")})


def chromium_required(request):
    """Blocking page shown until a Chromium (or Chrome) install is found (see middleware)."""
    found = find_chromium()
    if found and request.method == "POST" or found and request.GET.get("recheck"):
        return redirect("welcome")
    return render(
        request,
        "chromium.html",
        {
            "found": found,
            "chromium_paths": [
                ("Debian/Ubuntu", "sudo apt install chromium"),
                ("Ubuntu snap", "sudo snap install chromium"),
                ("Fedora", "sudo dnf install chromium"),
                ("Arch", "sudo pacman -S chromium"),
                ("macOS and Windows", "https://www.chromium.org/getting-involved/download-chromium/"),
            ],
        },
    )


@require_POST
def dev_reset(request):
    """Developer only: wipe the profile so setup can be re-tested from scratch."""
    if not os.environ.get("BROKER_POKER_DEV"):
        raise Http404
    Profile.objects.all().delete()
    return redirect("welcome")


@require_POST
def dev_live_demo(request):
    """Developer only: a one-site run against a local page with a CAPTCHA-like step, to try the live view
    without a real (submitting) run, since practice runs return before the CAPTCHA step.

    Reached from the button at the bottom of the welcome page when the app runs with BROKER_POKER_DEV=1."""
    if not os.environ.get("BROKER_POKER_DEV"):
        raise Http404
    active = _active_run()
    if active:
        return redirect("run", run_id=active.id)
    os.environ[config.ENV_DEMO_URL] = request.build_absolute_uri(reverse("dev_captcha_demo"))
    run = ScraperRun.objects.create(dry_run=True, only_slugs=[worker.DEMO_SLUG])
    SiteRunStatus.objects.create(
        run=run, slug=worker.DEMO_SLUG, display_name="Live view demo (local page)", order=0, needs_human=True
    )
    worker.start_run(run.id)
    return redirect("run", run_id=run.id)


def dev_captcha_demo(request):
    """The local page the demo scraper opens: an image CAPTCHA, a code field and a Submit button."""
    if not os.environ.get("BROKER_POKER_DEV"):
        raise Http404
    import random
    from urllib.parse import quote

    code = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=5))
    noise = "".join(
        f'<line x1="{random.randint(0, 160)}" y1="{random.randint(0, 50)}" x2="{random.randint(0, 160)}" '
        f'y2="{random.randint(0, 50)}" stroke="#888" stroke-width="1"/>'
        for _ in range(6)
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="160" height="50"><rect width="160" height="50" fill="#eee"/>'
        f'{noise}<text x="14" y="36" font-size="30" font-family="monospace" font-weight="bold" fill="#333" '
        f'letter-spacing="6">{code}</text></svg>'
    )
    return HttpResponse(f"""<!doctype html><meta charset="utf-8"><title>Live view demo</title>
<body style="font-family:sans-serif;max-width:32rem;margin:2rem auto"><h1>Demo form</h1>
<p>A stand-in for a broker form. Nothing here is sent anywhere.</p>
<p><label>Name<br><input value="Test Person" style="width:100%"></label></p>
<p><img id="captchaimg" alt="captcha" src="data:image/svg+xml,{quote(svg)}"><br>
<label>Type the code<br><input id="captchaCode" autocomplete="off"></label></p>
<p><button id="submit"
onclick="var ok=document.getElementById('captchaCode').value.toUpperCase()==='{code}';
this.textContent=ok?'Demo submitted: code correct'
:'Demo submitted: code WRONG (expected {code})'">Submit</button></p></body>""")
