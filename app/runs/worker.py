"""Sequential run worker: one scraper at a time (see design doc §10)."""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import threading
import time

from django.db import close_old_connections
from django.utils import timezone

from app import config, paths
from app.profiles.env_mapping import RIGHTS, profile_to_env, provided_fields
from app.profiles.models import Profile
from app.runs import debuglog, livecapture, runner
from app.runs.models import CaptchaSession, ScraperRun, SiteRunStatus
from app.scrapers import registry
from app.submissions.models import SubmittedRequest

SITE_TIMEOUT = float(os.environ.get(config.ENV_SITE_TIMEOUT, config.DEFAULT_SITE_TIMEOUT_SECONDS))
BROWSER_FAILURE_LIMIT = 3  # consecutive "Chromium would not start" failures before the run pauses itself
LOW_TEMP_SPACE_BYTES = 500 * 1024 * 1024  # each browser puts its temporary profile there
NOT_SUBMITTED = "Not submitted: practice run, nothing was sent."
DEMO_SLUG = "live-view-demo"  # developer-only: a local page with a CAPTCHA-like step (see views.dev_live_demo)
ALREADY_SENT_NOTE = "Already sent in an earlier run. Select it to send again."
# The only columns the worker writes. Saving just these keeps a stale in-memory row from overwriting
# `selected` / `skip_requested`, which the API changes while a site is running.
WORKER_FIELDS = [
    "status",
    "note",
    "warnings",
    "rights_used",
    "screenshots",
    "log_tail",
    "started_at",
    "finished_at",
    "updated_at",
]
_threads: dict[int, threading.Thread] = {}


def skip_reason(info, profile_rights, captcha_mode) -> str:
    """Why a site is left out of a run for this profile ("" = it runs)."""
    if not info.runnable:
        return info.skip_reason
    if not info.rights & set(profile_rights):
        offered = " and ".join(label.lower() for key, _, label, _ in RIGHTS if key in info.rights)
        return f"Skipped: this site only offers the {offered}, which you did not select."
    if captcha_mode == "skip" and info.needs_human:
        return "CAPTCHA/verification required, skip mode selected."
    return ""


def create_run(
    profile: Profile, *, dry_run=True, only_slugs=None, selected_slugs=None, show_scraper=False, debug_solve=True
) -> ScraperRun:
    """``selected_slugs``: the sites the user left selected (None = all, except ones already sent in a real run)."""
    rights = profile.active_rights()
    run = ScraperRun.objects.create(
        dry_run=dry_run,
        delete_enabled="delete" in rights,
        rights=rights,
        captcha_mode=profile.captcha_mode,
        only_slugs=only_slugs,
        show_scraper=show_scraper,
        debug_solve=debug_solve,
    )
    infos = registry.all_scrapers()
    only = set(only_slugs or ())
    selection = set(selected_slugs) if selected_slugs is not None else None
    if only:
        infos = [info for info in infos if info.slug in only]
    reasons = {info.slug: skip_reason(info, rights, run.captcha_mode) for info in infos}
    runnable = [info for info in infos if not reasons[info.slug]]
    skipped = [info for info in infos if reasons[info.slug]]
    # Human-attention sites first (solve mode) so the user can walk away afterwards.
    runnable.sort(key=lambda info: (not info.needs_human, info.slug))
    fields = provided_fields(profile.data)
    sent_before = set() if dry_run else set(SubmittedRequest.objects.values_list("slug", flat=True))
    rows = []
    for order, info in enumerate(runnable):
        duplicate = info.slug in sent_before
        selected = (info.slug in selection) if selection is not None else not duplicate
        rows.append(
            SiteRunStatus(
                run=run,
                slug=info.slug,
                display_name=info.display_name,
                order=order,
                needs_human=info.needs_human,
                fields_available=fields,
                selected=selected,
                duplicate=duplicate,
                note=ALREADY_SENT_NOTE if duplicate and not selected else "",
            )
        )
    for order, info in enumerate(skipped, start=len(runnable)):
        rows.append(
            SiteRunStatus(
                run=run,
                slug=info.slug,
                display_name=info.display_name,
                order=order,
                selected=False,
                needs_human=info.needs_human,
                status="skipped",
                note=reasons[info.slug],
            )
        )
    SiteRunStatus.objects.bulk_create(rows)
    return run


def _rights(run: ScraperRun) -> list:
    return list(run.rights) or ["access", "opt_out", "list_of_third_parties"] + (
        ["delete"] if run.delete_enabled else []
    )


def _wait_for_user(site: SiteRunStatus, prompt: str, kind: str):
    session = CaptchaSession.objects.create(site_run=site, kind=kind, prompt=prompt)
    SiteRunStatus.objects.filter(pk=site.pk).update(status="waiting_captcha", updated_at=timezone.now())
    deadline = time.monotonic() + runner.WAIT_LIMIT_SECONDS
    while time.monotonic() < deadline:
        session.refresh_from_db()
        if session.status == "answered":
            SiteRunStatus.objects.filter(pk=site.pk).update(status="in_progress", updated_at=timezone.now())
            return session.answer
        if session.status == "gave_up":  # "Cannot complete": the runner stops the scraper and the run moves on
            return None
        if (
            ScraperRun.objects.filter(pk=site.run_id, cancel_requested=True).exists()
            or SiteRunStatus.objects.filter(pk=site.pk, skip_requested=True).exists()
        ):
            session.status = "cancelled"  # the user cancelled/skipped while it waited: not a timeout
            session.save(update_fields=["status"])
            return None
        time.sleep(0.5)
    session.status = "timed_out"
    session.save(update_fields=["status"])
    return None


def process_run(run_id: int) -> None:
    """Synchronous body of the worker (the thread target)."""
    try:
        _process_run(run_id)
    finally:
        debuglog.write_run(run_id)


def _process_run(run_id: int) -> None:
    run = ScraperRun.objects.get(pk=run_id)
    profile = Profile.current()
    data = profile.data
    run.status, run.started_at = "running", run.started_at or timezone.now()
    run.pause_requested = False
    run.save(update_fields=["status", "started_at", "pause_requested"])
    start_failures: list[SiteRunStatus] = []  # consecutive sites whose browser would not start
    for site in list(run.sites.filter(status="pending", selected=True)):
        site.refresh_from_db()  # the user may have deselected it while the run was paused
        if site.status != "pending" or not site.selected:
            continue
        debuglog.write_run(run_id)  # results of the sites finished so far
        if ScraperRun.objects.filter(pk=run_id, cancel_requested=True).exists():
            break
        if ScraperRun.objects.filter(pk=run_id, pause_requested=True).exists():
            ScraperRun.objects.filter(pk=run_id).update(status="paused")
            return  # pending sites stay pending; resume_run() continues from here
        info = _demo_info() if site.slug == DEMO_SLUG else registry.get(site.slug)
        if info is None:
            site.status, site.note = "skipped", "Scraper no longer exists."
            site.save(update_fields=WORKER_FIELDS)
            continue
        created = False
        if not run.dry_run:
            _, created = SubmittedRequest.objects.get_or_create(slug=site.slug, defaults={"run_id": run.id})
            if not created and not site.duplicate:  # (a selected duplicate is the user's explicit choice)
                site.status, site.note = "skipped", "Already submitted once — blocked to avoid a duplicate request."
                site.save(update_fields=WORKER_FIELDS)
                continue
        run.refresh_from_db(fields=["show_scraper", "debug_solve"])  # the live-view toggle can change between sites
        # Headed only where a human must act; BROKER_POKER_HEADLESS_ALL forces headless (servers/CI).
        # With no display (or BROKER_POKER_LIVE_VIEW=1) a human step runs headless and the CAPTCHA is
        # shown inside the run page instead (livecapture.py).
        has_display = bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
        no_display = sys.platform.startswith("linux") and not has_display  # Windows and macOS always have one
        live = run.show_scraper or (
            site.needs_human
            and run.captcha_mode != "skip"
            and (no_display or bool(os.environ.get("BROKER_POKER_LIVE_VIEW")))
        )
        headless = live or not site.needs_human or bool(os.environ.get("BROKER_POKER_HEADLESS_ALL"))
        env = profile_to_env(
            data,
            dry_run=run.dry_run,
            delete=run.delete_enabled,
            headless=headless,
            rights=_rights(run),
            twocaptcha_key=profile.twocaptcha_key if run.captcha_mode == "2captcha" else "",
        )
        if not headless and no_display:
            site.status, site.finished_at = "failed", timezone.now()
            site.note = (
                "This site needs a visible browser window but no display was found (DISPLAY/WAYLAND_DISPLAY "
                "unset). Start the app from a desktop terminal session."
            )
            site.save(update_fields=WORKER_FIELDS)
            continue
        # Debug runs can watch without being able to solve: a human step then ends the site instead of waiting.
        no_human = run.captcha_mode == "skip" or (run.show_scraper and not run.debug_solve)
        if live:
            port = livecapture.free_port()
            env[config.ENV_DEBUG_PORT] = str(port)
            livecapture.register(site.pk, port)
        site.status, site.started_at, site.rights_used = "in_progress", timezone.now(), _rights(run)
        site.save(update_fields=WORKER_FIELDS)
        cwd = paths.runs_dir() / f"run_{run.id}" / site.slug
        try:
            result = runner.run_scraper(
                info.path,
                env,
                cwd,
                no_human=no_human,
                timeout=SITE_TIMEOUT,
                on_wait=lambda prompt, kind, current=site: _wait_for_user(current, prompt, kind),
                should_cancel=lambda current=site: ScraperRun.objects.filter(pk=run_id, cancel_requested=True).exists()
                or SiteRunStatus.objects.filter(pk=current.pk, skip_requested=True).exists(),
            )
        finally:
            livecapture.unregister(site.pk)
        site.status, site.note, site.warnings = result.status, result.note, result.warnings
        # Only release the "already submitted" record when we know nothing was sent: the browser never started, or
        # a human step was skipped. After any other failure (crash, timeout, cancel) the form may already have
        # gone out, so the record stays and a retry needs the user's explicit choice to send again.
        nothing_sent = "FailedToStartBrowser" in result.note or "Needs a human" in result.note
        if created and result.status != "completed" and nothing_sent:
            SubmittedRequest.objects.filter(slug=site.slug, run_id=run.id).delete()
        if no_human and run.captcha_mode != "skip" and site.status == "skipped" and "Needs a human" in site.note:
            site.note = "Needs a human step (CAPTCHA); solving is turned off for this debug run."
        if run.dry_run and site.status == "completed":
            site.note = (site.note + " " if site.note else "") + NOT_SUBMITTED
        if site.captchas.filter(status="cancelled").exists() and result.note == "no answer received":
            site.note = "cancelled"
        if SiteRunStatus.objects.filter(pk=site.pk, skip_requested=True).exists():
            site.status, site.note = "skipped", "Skipped by you (debug) while it was running."
        elif site.captchas.filter(status="gave_up").exists():
            site.status, site.note = "failed", (
                "Cannot complete: you marked this step (CAPTCHA/verification) as "
                "not solvable, so the site was left unfinished."
            )
        site.screenshots, site.log_tail, site.finished_at = result.screenshots, result.log_tail, timezone.now()
        site.save(update_fields=WORKER_FIELDS)
        start_failures = start_failures + [site] if "FailedToStartBrowser" in result.note else []
        if len(start_failures) >= BROWSER_FAILURE_LIMIT:
            _pause_for_browser_failures(run_id, start_failures)
            return
    # A pause asked for during the last selected site still pauses when deselected sites are left, so the user
    # can select one of them. Resuming with none selected just finishes the run.
    if (
        ScraperRun.objects.filter(pk=run_id, pause_requested=True, cancel_requested=False).exists()
        and run.sites.filter(status="pending").exists()
    ):
        ScraperRun.objects.filter(pk=run_id).update(status="paused")
        return
    run.refresh_from_db()
    run.sites.filter(status="pending", selected=False).update(status="skipped", note="Left out by you.")
    run.sites.filter(status="pending").update(status="skipped", note="Run cancelled.")  # (only after a cancel)
    run.status = "cancelled" if run.cancel_requested else "complete"
    run.finished_at = timezone.now()
    run.save(update_fields=["status", "finished_at"])


def _pause_for_browser_failures(run_id: int, sites: list[SiteRunStatus]) -> None:
    """Chromium would not start several times in a row: that is the machine (full /tmp, leftover browser
    processes, no memory), not the sites. Stop instead of failing every remaining site, and put the failed
    sites back so Resume retries them."""
    for site in sites:
        SiteRunStatus.objects.filter(pk=site.pk).update(
            status="pending", note="", started_at=None, finished_at=None, updated_at=timezone.now()
        )
    ScraperRun.objects.filter(pk=run_id).update(
        status="paused",
        pause_requested=False,
        pause_note=(
            f"Chromium would not start {len(sites)} times in a row, so the run was paused instead of failing the "
            f"remaining sites. {_browser_start_advice()} Then press Resume."
        ),
    )


def _browser_start_advice() -> str:
    """What is most likely wrong. Every browser writes a temporary profile into the temp folder, so a full
    (or quota-limited) one stops Chromium from starting at all; check that rather than guess."""
    folder = tempfile.gettempdir()
    try:
        with tempfile.TemporaryFile(dir=folder) as probe:  # fails when a quota is used up
            probe.write(b"\0" * 1024 * 1024)
        full = shutil.disk_usage(folder).free < LOW_TEMP_SPACE_BYTES
    except OSError:
        full = True
    if full:
        return (
            f"The temporary folder {folder} is full or nearly full, and Chromium needs space there to start. "
            "Free some up."
        )
    return (
        f"The temporary folder {folder} has space, so check that the computer is not out of memory, close any "
        "leftover headless browser processes (restarting the computer also works) and check that Chromium "
        "opens normally."
    )


def _demo_info():
    """The developer-only local demo page, run like a scraper (see demo_scraper.py)."""
    return registry.ScraperInfo(
        slug=DEMO_SLUG,
        display_name="Live view demo (local page)",
        needs_human=True,
        path=paths.REPO_ROOT / "app" / "runs" / "demo_scraper.py",
    )


def _thread_main(run_id: int) -> None:
    try:
        process_run(run_id)
    finally:
        close_old_connections()


def start_run(run_id: int) -> None:
    thread = threading.Thread(target=_thread_main, args=(run_id,), daemon=True, name=f"run-{run_id}")
    _threads[run_id] = thread
    thread.start()


def pause_run(run_id: int, pause: bool = True) -> None:
    """Stop after the scraper that is running now finishes (the worker checks between sites).
    ``pause=False`` withdraws the request before it takes effect."""
    ScraperRun.objects.filter(pk=run_id, status="running").update(pause_requested=pause)


def resume_run(run_id: int) -> bool:
    if not ScraperRun.objects.filter(pk=run_id, status="paused").update(
        status="running", pause_requested=False, pause_note=""
    ):
        return False
    start_run(run_id)
    return True


def abandon_run(run_id: int) -> None:
    """Stop the run now and close it for good: the scraper in flight is killed, the rest is skipped."""
    ScraperRun.objects.filter(pk=run_id).update(cancel_requested=True)
    thread = _threads.get(run_id)
    if thread and thread.is_alive():
        thread.join(20)  # the worker notices, kills the scraper's process group and closes the run itself
    run = ScraperRun.objects.filter(pk=run_id).exclude(status__in=["complete", "cancelled"]).first()
    if run:  # paused, or no live worker (app restarted / thread gone)
        SiteRunStatus.objects.filter(run=run, status__in=["in_progress", "waiting_captcha"]).update(
            status="failed", note="Run abandoned.", updated_at=timezone.now()
        )
        SiteRunStatus.objects.filter(run=run, status="pending").update(
            status="skipped", note="Run abandoned.", updated_at=timezone.now()
        )
        run.status, run.finished_at, run.pause_note = "cancelled", timezone.now(), ""
        run.save(update_fields=["status", "finished_at", "pause_note"])
    debuglog.write_run(run_id)


def recover_interrupted() -> None:
    """On launch: rows left in progress failed; a run left 'running' by a closed app comes back *paused*
    (not restarted on its own), so the user can resume it or abandon it before any browser opens."""
    SiteRunStatus.objects.filter(status__in=["in_progress", "waiting_captcha"]).update(
        status="failed", note="Interrupted (app was closed during this site).", updated_at=timezone.now()
    )
    ScraperRun.objects.filter(status="running").update(
        status="paused",
        pause_requested=False,
        pause_note="The app was closed while this run was in progress. Resume to continue, or abandon it.",
    )
