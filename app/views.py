import json
import os
from datetime import timedelta
from pathlib import Path

from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from app import paths
from app.emails import helper as emails
from app.exports import bundle
from app.profiles.env_mapping import RIGHTS, find_chromium, import_dotenv, maids, provided_fields
from app.profiles.forms import STEP_KEYS, STEPS
from app.profiles.models import Profile
from app.runs import debuglog, worker
from app.runs.models import ScraperRun, SiteRunStatus
from app.scrapers import registry
from app.submissions.models import SubmittedRequest
from src.state_privacy_request_factory.states_that_have_privacy_laws import StateHasPrivacyLaws

REPO_ENV = paths.REPO_ROOT / ".env"


def _state_has_law(state: str) -> bool:
    try:
        return StateHasPrivacyLaws[state.upper().replace(" ", "_")].value
    except KeyError:
        return False


def welcome(request):
    p = Profile.current()
    active = ScraperRun.objects.filter(status__in=["running", "paused"]).order_by("-id").first()
    return render(request, "welcome.html", {"profile": p, "active_run": active, "env_available": REPO_ENV.exists() and bool(os.environ.get("BROKER_POKER_DEV")),
        "dev": bool(os.environ.get("BROKER_POKER_DEV"))})


def step(request, key):
    if key not in STEP_KEYS:
        raise Http404
    idx = STEP_KEYS.index(key)
    _, title, Form = STEPS[idx]
    profile = Profile.current()
    data = profile.data
    initial = {**data, "rights": profile.active_rights() if profile.rights or profile.complete else
               ["access", "opt_out", "list_of_third_parties"],
               "captcha_mode": profile.captcha_mode, "twocaptcha_api_key": profile.twocaptcha_key}
    posted_maids = [m.strip() for m in request.POST.getlist("ADVERTISING_ID") if m.strip()] if request.method == "POST" else None
    if request.method == "POST":
        form = Form(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            if key == "rights":
                profile.rights = [k for k in (r[0] for r in RIGHTS) if k in cd["rights"]]
                profile.delete_enabled = "delete" in profile.rights
            elif key == "captcha":
                profile.captcha_mode = cd["captcha_mode"]
                profile.twocaptcha_key = cd["twocaptcha_api_key"] if cd["captcha_mode"] == "2captcha" else ""
            else:
                data.update({k: (v or "").strip() for k, v in cd.items()})
                if key == "optional":
                    data["ADVERTISING_IDS"] = posted_maids
                    data["ADVERTISING_ID"] = posted_maids[0] if posted_maids else ""
                profile.data = data
            if idx == len(STEPS) - 1:
                profile.complete = True
            profile.save()  # saved after every step so closing the app loses nothing
            if idx == len(STEPS) - 1:
                return redirect("summary")
            return redirect("step", key=STEP_KEYS[idx + 1])
    else:
        form = Form(initial=initial)
    state = data.get("STATE", "")
    return render(request, "step.html", {
        "form": form, "title": title, "key": key, "n": idx + 1, "total": len(STEPS),
        "prev": STEP_KEYS[idx - 1] if idx else None,
        "no_law_warning": key == "rights" and bool(state) and not _state_has_law(state), "state": state,
        "rights_info": {r[0]: r[3] for r in RIGHTS},
        "maids": (posted_maids if posted_maids is not None else maids(data)) or [""] if key == "optional" else None})


def _site_rows(profile):
    infos = registry.all_scrapers()
    sent = set(SubmittedRequest.objects.values_list("slug", flat=True))
    rows = []
    for i in infos:
        reason = worker.skip_reason(i, profile.active_rights(), profile.captcha_mode)
        rows.append({"info": i, "skipped": bool(reason), "reason": reason, "duplicate": i.slug in sent})
    rows.sort(key=lambda r: (r["skipped"], not r["info"].needs_human, r["info"].slug))
    return rows


def summary(request):
    profile = Profile.current()
    if not profile.complete:
        return redirect("step", key="identity")
    data = profile.data
    if request.method == "POST":
        dry = request.POST.get("mode") != "live"
        if not dry and request.POST.get("confirm_live") != "on":
            return redirect("summary")
        active = ScraperRun.objects.filter(status__in=["running", "paused"]).order_by("-id").first()
        if active:  # one run at a time: a double click / reload must not start a second browser fleet
            return redirect("run", run_id=active.id)
        only = [s.strip() for s in request.POST.get("only", "").split(",") if s.strip()] or None
        picked = request.POST.getlist("site") if request.POST.get("site_list") else None
        run = worker.create_run(profile, dry_run=dry, only_slugs=only, selected_slugs=picked,
                                show_scraper=request.POST.get("show_scraper") == "on",
                                debug_solve=request.POST.get("debug_solve") == "on")
        worker.start_run(run.id)
        return redirect("run", run_id=run.id)
    rows = _site_rows(profile)
    batches = emails.batches()
    return render(request, "summary.html", {
        "profile": profile, "data": data, "rows": rows,
        "rights_text": ", ".join(r[2].replace("Right to ", "") for r in RIGHTS if r[0] in profile.active_rights()),
        "n_run": sum(not r["skipped"] and not r["duplicate"] for r in rows), "n_skip": sum(r["skipped"] for r in rows),
        "n_human": sum(1 for r in rows if not r["skipped"] and r["info"].needs_human),
        "email_batches": [{"n": n + 1, "to": ", ".join(b), "count": len(b), "mailto": emails.mailto(b)}
                          for n, b in enumerate(batches)],
        "email_subject": emails.subject(), "email_body": emails.body(data, "delete" in profile.active_rights()),
        "email_state_warning": data.get("STATE", "").lower() != "minnesota",
        "no_law": not _state_has_law(data.get("STATE", "")),
        "fields": provided_fields(data), "previous_runs": ScraperRun.objects.order_by("-id")[:5]})


@ensure_csrf_cookie
def run_page(request, run_id):
    run = get_object_or_404(ScraperRun, pk=run_id)
    if run.status in ("complete", "cancelled") and request.GET.get("live") != "1":
        return redirect("done", run_id=run.id)
    return render(request, "run.html", {"run": run, "sites": run.sites.all()})


def done(request, run_id):
    run = get_object_or_404(ScraperRun, pk=run_id)
    sites = list(run.sites.all())
    c = {k: sum(s.status == k for s in sites) for k in ("completed", "failed", "skipped")}
    followups = [s for s in sites if s.status != "completed" or (run.dry_run)]
    profile = Profile.current()
    return render(request, "done.html", {
        "run": run, "sites": sites, "c": c, "total": len(sites), "profile": profile,
        "email_batches": [{"n": n + 1, "count": len(b), "mailto": emails.mailto(b)} for n, b in enumerate(emails.batches())],
        "followups": len(followups)})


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
    for s in run.sites.exclude(status="skipped", note__startswith="Already"):
        if run.dry_run or s.status != "completed" or "delete" not in (s.rights_used or []):
            lines += ["BEGIN:VEVENT", f"UID:bp-{run.id}-{s.slug}@broker-poker", f"DTSTAMP:{timezone.now():%Y%m%dT%H%M%SZ}",
                      f"DTSTART;VALUE=DATE:{when}",
                      f"SUMMARY:Follow up with {s.display_name} (privacy request)", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    resp = HttpResponse("\r\n".join(lines) + "\r\n", content_type="text/calendar")
    resp["Content-Disposition"] = f'attachment; filename="broker-poker-{months}mo.ics"'
    return resp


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
        pw, plain = request.POST.get("password", ""), request.POST.get("plaintext") == "on"
        if not plain and len(pw) < 8:
            return render(request, "export.html", {"error": "Choose a password of at least 8 characters, or tick plaintext."})
        run_id = request.POST.get("run_id")
        runs = None
        if run_id:
            runs = [{"id": r.id, "dry_run": r.dry_run, "status": r.status, "started": str(r.started_at),
                     "sites": [{"slug": s.slug, "status": s.status, "note": s.note, "rights": s.rights_used,
                                "fields": s.fields_available} for s in r.sites.all()]}
                    for r in ScraperRun.objects.filter(status__in=["complete", "cancelled"])
                    if run_id == "all" or str(r.id) == run_id]
        _, logs = _export_logs(run_id)
        blob = bundle.export_bundle({"profile": profile.data, "settings": {
            "delete_enabled": profile.delete_enabled, "rights": profile.active_rights(),
            "captcha_mode": profile.captcha_mode}}, None if plain else pw, runs, debug_logs=logs)
        resp = HttpResponse(blob, content_type="application/zip")
        resp["Content-Disposition"] = 'attachment; filename="broker_poker_export.zip"'
        return resp
    run_id = request.GET.get("run")
    log_run, logs = _export_logs(run_id)
    return render(request, "export.html", {"run_id": run_id, "dev": bool(os.environ.get("BROKER_POKER_DEV")),
                                           "log_run": log_run, "log_count": len(logs or {})})


def import_profile(request):
    ctx = {}
    if request.method == "POST" and request.FILES.get("file"):
        blob = request.FILES["file"].read(20_000_000)
        try:
            doc = bundle.import_bundle(blob, request.POST.get("password") or None)
            if not isinstance(doc, dict) or not isinstance(doc.get("profile"), dict) \
                    or not isinstance(doc.get("settings", {}), dict):
                raise bundle.BundleError("The export could not be read.")
            p = Profile.current()
            p.data = doc["profile"]
            st = doc.get("settings", {})
            p.rights = [r for r in st.get("rights", []) if r in dict.fromkeys(x[0] for x in RIGHTS)]
            p.delete_enabled = "delete" in p.rights if p.rights else bool(st.get("delete_enabled"))
            p.captcha_mode = st.get("captcha_mode", "solve")
            if p.captcha_mode == "2captcha":  # the API key is never exported
                p.captcha_mode = "solve"
            p.complete = True
            p.save()
            return redirect("summary")
        except (bundle.BundleError, KeyError) as e:
            ctx["error"] = str(e) if isinstance(e, bundle.BundleError) else "The export is incomplete."
    return render(request, "import.html", ctx)


@require_POST
def import_env(request):
    if not (REPO_ENV.exists() and os.environ.get("BROKER_POKER_DEV")):
        raise Http404
    p = Profile.current()
    p.data = import_dotenv(REPO_ENV)
    p.complete = True
    p.save()
    return redirect("summary")


def history(request):
    if request.method == "POST":
        SubmittedRequest.objects.filter(slug=request.POST.get("slug")).delete()
        return redirect("history")
    return render(request, "history.html", {"rows": SubmittedRequest.objects.order_by("slug")})


def chromium_required(request):
    """Blocking page shown until a Chrome/Chromium install is found (see middleware)."""
    found = find_chromium()
    if found and request.method == "POST" or found and request.GET.get("recheck"):
        return redirect("welcome")
    return render(request, "chromium.html", {"found": found, "chromium_paths": [
        ("Debian/Ubuntu", "sudo apt install chromium"), ("Ubuntu snap", "sudo snap install chromium"),
        ("Fedora", "sudo dnf install chromium"), ("macOS", "brew install --cask google-chrome"),
        ("Windows", "https://www.google.com/chrome/")]})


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
    without a real (submitting) run, since practice runs return before the CAPTCHA step."""
    if not os.environ.get("BROKER_POKER_DEV"):
        raise Http404
    active = ScraperRun.objects.filter(status__in=["running", "paused"]).order_by("-id").first()
    if active:
        return redirect("run", run_id=active.id)
    os.environ["BP_DEMO_URL"] = request.build_absolute_uri(reverse("dev_captcha_demo"))
    run = ScraperRun.objects.create(dry_run=True, only_slugs=[worker.DEMO_SLUG])
    SiteRunStatus.objects.create(run=run, slug=worker.DEMO_SLUG, display_name="Live view demo (local page)",
                                 order=0, needs_human=True)
    worker.start_run(run.id)
    return redirect("run", run_id=run.id)


def dev_captcha_demo(request):
    """The local page the demo scraper opens: an image CAPTCHA, a code field and a Submit button."""
    if not os.environ.get("BROKER_POKER_DEV"):
        raise Http404
    import random
    from urllib.parse import quote
    code = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=5))
    noise = "".join(f'<line x1="{random.randint(0, 160)}" y1="{random.randint(0, 50)}" x2="{random.randint(0, 160)}" '
                    f'y2="{random.randint(0, 50)}" stroke="#888" stroke-width="1"/>' for _ in range(6))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="160" height="50"><rect width="160" height="50" fill="#eee"/>'
           f'{noise}<text x="14" y="36" font-size="30" font-family="monospace" font-weight="bold" fill="#333" '
           f'letter-spacing="6">{code}</text></svg>')
    return HttpResponse(f"""<!doctype html><meta charset="utf-8"><title>Live view demo</title>
<body style="font-family:sans-serif;max-width:32rem;margin:2rem auto"><h1>Demo form</h1>
<p>A stand-in for a broker form. Nothing here is sent anywhere.</p>
<p><label>Name<br><input value="Test Person" style="width:100%"></label></p>
<p><img id="captchaimg" alt="captcha" src="data:image/svg+xml,{quote(svg)}"><br>
<label>Type the code<br><input id="captchaCode" autocomplete="off"></label></p>
<p><button id="submit" onclick="var ok=document.getElementById('captchaCode').value.toUpperCase()==='{code}';
this.textContent=ok?'Demo submitted: code correct':'Demo submitted: code WRONG (expected {code})'">Submit</button></p></body>""")
