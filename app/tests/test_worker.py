import threading
import time
from pathlib import Path

import pytest

from app.profiles.models import Profile
from app.runs import worker
from app.runs.models import CaptchaSession, ScraperRun
from app.scrapers.registry import ScraperInfo
from app.submissions.models import SubmittedRequest

FX = Path(__file__).parent / "fixtures"


def info(slug, file, **kw):
    return ScraperInfo(slug=slug, display_name=slug + ".com", path=FX / file, **kw)


@pytest.fixture
def fake_registry(monkeypatch):
    infos = [info("okp", "ok_scraper.py"), info("prompt", "prompt_scraper.py", needs_human=True),
             info("dead", "ok_scraper.py", status="not_automatable")]
    monkeypatch.setattr("app.scrapers.registry.all_scrapers", lambda *a, **k: infos)
    monkeypatch.setattr("app.scrapers.registry.get", lambda s: next((i for i in infos if i.slug == s), None))


@pytest.fixture
def profile(db):
    p = Profile.current()
    p.data = {"FIRST_NAME": "Jo", "EMAIL": "a@b.c", "STATE": "Minnesota"}
    p.save()
    return p


def test_profile_pii_is_encrypted(profile):
    assert b"a@b.c" not in bytes(profile.encrypted_pii)
    assert Profile.objects.get().data["EMAIL"] == "a@b.c"


def test_create_run_orders_human_first_and_skips(fake_registry, profile):
    run = worker.create_run(profile)
    s = list(run.sites.all())
    assert [x.slug for x in s][:2] == ["prompt", "okp"]
    assert s[2].slug == "dead" and s[2].status == "skipped"


def test_skip_mode_filters_human(fake_registry, profile):
    profile.captcha_mode = "skip"
    run = worker.create_run(profile)
    assert run.sites.get(slug="prompt").status == "skipped"


@pytest.mark.django_db(transaction=True)
def test_full_run_with_pause(fake_registry, profile):
    run = worker.create_run(profile)

    def answerer():
        for _ in range(100):
            cs = CaptchaSession.objects.filter(status="waiting").first()
            if cs:
                cs.answer, cs.status = "42", "answered"
                cs.save()
                if cs.kind == "text":
                    return
            time.sleep(0.2)
    t = threading.Thread(target=answerer)
    t.start()
    worker.process_run(run.id)
    t.join()
    run.refresh_from_db()
    assert run.status == "complete"
    assert run.sites.get(slug="prompt").status == "completed"
    assert run.sites.get(slug="okp").status == "completed"
    assert CaptchaSession.objects.count() == 2


@pytest.mark.django_db(transaction=True)
def test_ledger_unticks_a_site_already_sent_and_only_resends_when_ticked(fake_registry, profile):
    profile.captcha_mode = "skip"
    r1 = worker.create_run(profile, dry_run=False)
    worker.process_run(r1.id)
    assert SubmittedRequest.objects.filter(slug="okp").exists()
    r2 = worker.create_run(profile, dry_run=False)  # default: the duplicate starts unticked and is not run
    s = r2.sites.get(slug="okp")
    assert s.duplicate and not s.selected and "Already sent" in s.note
    worker.process_run(r2.id)
    s.refresh_from_db()
    assert s.status == "skipped" and s.note == "Left out by you."
    r3 = worker.create_run(profile, dry_run=False, selected_slugs=["okp"])  # ticked on purpose (after the confirmation)
    assert r3.sites.get(slug="okp").selected
    worker.process_run(r3.id)
    assert r3.sites.get(slug="okp").status == "completed"


@pytest.mark.django_db(transaction=True)
def test_dry_run_does_not_write_ledger(fake_registry, profile):
    profile.captcha_mode = "skip"
    worker.process_run(worker.create_run(profile).id)
    assert SubmittedRequest.objects.count() == 0


def test_pause_stops_after_current_site_and_resumes(db, monkeypatch):
    from app.runs import worker
    from app.runs.models import ScraperRun, SiteRunStatus
    run = ScraperRun.objects.create()
    for n, s in enumerate("abc"):
        SiteRunStatus.objects.create(run=run, slug=s, display_name=s, order=n)
    monkeypatch.setattr(worker.registry, "get", lambda slug: type("I", (), {"path": slug})())
    monkeypatch.setattr(worker, "_wait_for_user", lambda *a: None)
    ran = []

    def fake(path, *a, **k):
        ran.append(path)
        ScraperRun.objects.filter(pk=run.id).update(pause_requested=True)  # user clicks pause mid-site
        return type("R", (), {"status": "completed", "note": "", "warnings": 0, "screenshots": [], "log_tail": ""})()
    monkeypatch.setattr(worker.runner, "run_scraper", fake)
    monkeypatch.setattr(worker, "start_run", lambda rid: None)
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
    monkeypatch.setattr(worker.runner, "run_scraper", lambda path, *a, **k: type("R", (), {
        "status": "failed" if "ok_" not in str(path) else "completed", "note": "boom", "warnings": 0,
        "screenshots": [], "log_tail": "trace here"})())
    monkeypatch.setattr(worker.registry, "get", lambda s: type("I", (), {"path": FX / "ok_scraper.py"})())
    worker.process_run(run.id)
    d = paths.debug_logs_dir() / f"run_{run.id}"
    assert json.loads((d / "results.json").read_text())["okp"] == "succeeded"
    assert not (d / "okp.log").exists()
    run.sites.filter(slug="okp").update(status="failed", note="the error shown in the app", log_tail="tb")
    debuglog.write_run(run.id)
    assert json.loads((d / "results.json").read_text())["okp"] == "failed"
    assert "the error shown in the app" in (d / "okp.log").read_text()
