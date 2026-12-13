import threading
import time
from pathlib import Path

import pytest

from app.profiles.models import Profile
from app.runs import worker
from app.runs.models import CaptchaSession
from app.scrapers.registry import ScraperInfo
from app.submissions.models import SubmittedRequest

FIXTURES = Path(__file__).parent / "fixtures"


def info(slug, file, **kwargs):
    return ScraperInfo(slug=slug, display_name=slug + ".com", path=FIXTURES / file, **kwargs)


@pytest.fixture
def fake_registry(monkeypatch):
    infos = [
        info("okp", "ok_scraper.py"),
        info("prompt", "prompt_scraper.py", needs_human=True),
        info("dead", "ok_scraper.py", status="not_automatable"),
    ]
    monkeypatch.setattr("app.scrapers.registry.all_scrapers", lambda *a, **kwargs: infos)
    monkeypatch.setattr(
        "app.scrapers.registry.get", lambda site: next((info for info in infos if info.slug == site), None)
    )


@pytest.fixture
def profile(db):
    profile = Profile.current()
    profile.data = {"FIRST_NAME": "Jo", "EMAIL": "a@b.c", "STATE": "Minnesota"}
    profile.save()
    return profile


def test_profile_pii_is_encrypted(profile):
    assert b"a@b.c" not in bytes(profile.encrypted_pii)
    assert Profile.objects.get().data["EMAIL"] == "a@b.c"


def test_create_run_orders_human_first_and_skips(fake_registry, profile):
    run = worker.create_run(profile)
    site = list(run.sites.all())
    assert [x.slug for x in site][:2] == ["prompt", "okp"]
    assert site[2].slug == "dead" and site[2].status == "skipped"


def test_skip_mode_filters_human(fake_registry, profile):
    profile.captcha_mode = "skip"
    run = worker.create_run(profile)
    assert run.sites.get(slug="prompt").status == "skipped"


@pytest.mark.django_db(transaction=True)
def test_full_run_with_pause(fake_registry, profile):
    run = worker.create_run(profile)

    def answerer():
        for _ in range(100):
            session = CaptchaSession.objects.filter(status="waiting").first()
            if session:
                session.answer, session.status = "42", "answered"
                session.save()
                if session.kind == "text":
                    return
            time.sleep(0.2)

    thread = threading.Thread(target=answerer)
    thread.start()
    worker.process_run(run.id)
    thread.join()
    run.refresh_from_db()
    assert run.status == "complete"
    assert run.sites.get(slug="prompt").status == "completed"
    assert run.sites.get(slug="okp").status == "completed"
    assert CaptchaSession.objects.count() == 2


@pytest.mark.django_db(transaction=True)
def test_ledger_unticks_a_site_already_sent_and_only_resends_when_ticked(fake_registry, profile):
    profile.captcha_mode = "skip"
    first_run = worker.create_run(profile, dry_run=False)
    worker.process_run(first_run.id)
    assert SubmittedRequest.objects.filter(slug="okp").exists()
    second_run = worker.create_run(profile, dry_run=False)  # default: the duplicate starts deselected and is not run
    site = second_run.sites.get(slug="okp")
    assert site.duplicate and not site.selected and "Already sent" in site.note
    worker.process_run(second_run.id)
    site.refresh_from_db()
    assert site.status == "skipped" and site.note == "Left out by you."
    third_run = worker.create_run(
        profile, dry_run=False, selected_slugs=["okp"]
    )  # selected on purpose (after the confirmation)
    assert third_run.sites.get(slug="okp").selected
    worker.process_run(third_run.id)
    assert third_run.sites.get(slug="okp").status == "completed"


@pytest.mark.django_db(transaction=True)
def test_dry_run_does_not_write_ledger(fake_registry, profile):
    profile.captcha_mode = "skip"
    worker.process_run(worker.create_run(profile).id)
    assert SubmittedRequest.objects.count() == 0


def test_pause_stops_after_current_site_and_resumes(db, monkeypatch):
    from app.runs import worker
    from app.runs.models import ScraperRun, SiteRunStatus

    run = ScraperRun.objects.create()
    for order, site in enumerate("abc"):
        SiteRunStatus.objects.create(run=run, slug=site, display_name=site, order=order)
    monkeypatch.setattr(worker.registry, "get", lambda slug: type("I", (), {"path": slug})())
    monkeypatch.setattr(worker, "_wait_for_user", lambda *a: None)
    ran = []

    def fake(path, *a, **kwargs):
        ran.append(path)
        ScraperRun.objects.filter(pk=run.id).update(pause_requested=True)  # user clicks pause mid-site
        return type("R", (), {"status": "completed", "note": "", "warnings": 0, "screenshots": [], "log_tail": ""})()

    monkeypatch.setattr(worker.runner, "run_scraper", fake)
    monkeypatch.setattr(worker, "start_run", lambda run_id: None)
    worker.process_run(run.id)
    run.refresh_from_db()
    assert ran == ["a"] and run.status == "paused"
    assert list(run.sites.filter(status="pending").values_list("slug", flat=True)) == ["b", "c"]
    assert worker.resume_run(run.id) and not worker.resume_run(run.id)


def test_debug_logs_written_per_run(fake_registry, profile, monkeypatch):
    import json

    from app import paths
    from app.runs import debuglog

    profile.captcha_mode = "skip"
    run = worker.create_run(profile)
    monkeypatch.setattr(
        worker.runner,
        "run_scraper",
        lambda path, *a, **kwargs: type(
            "R",
            (),
            {
                "status": "failed" if "ok_" not in str(path) else "completed",
                "note": "boom",
                "warnings": 0,
                "screenshots": [],
                "log_tail": "trace here",
            },
        )(),
    )
    monkeypatch.setattr(worker.registry, "get", lambda site: type("I", (), {"path": FIXTURES / "ok_scraper.py"})())
    worker.process_run(run.id)
    data = paths.debug_logs_dir() / f"run_{run.id}"
    assert json.loads((data / "results.json").read_text())["okp"] == "succeeded"
    assert not (data / "okp.log").exists()
    run.sites.filter(slug="okp").update(status="failed", note="the error shown in the app", log_tail="tb")
    debuglog.write_run(run.id)
    assert json.loads((data / "results.json").read_text())["okp"] == "failed"
    assert "the error shown in the app" in (data / "okp.log").read_text()
