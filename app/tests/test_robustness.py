"""Browser-start failures pause the run; one run at a time; export log status; the developer live-view demo."""

import io
import zipfile

import pytest

from app.profiles.models import Profile
from app.runs import debuglog, worker
from app.runs.models import ScraperRun, SiteRunStatus
from app.tests.test_views import csrf_post

START_FAIL = "Scraper crashed: pydoll.exceptions.FailedToStartBrowser: Failed to start the browser"


def result(status="completed", note=""):
    return type("R", (), {"status": status, "note": note, "warnings": 0, "screenshots": [], "log_tail": ""})()


def make_run(order):
    run = ScraperRun.objects.create()
    for info in range(order):
        SiteRunStatus.objects.create(run=run, slug=f"s{info}", display_name=f"s{info}", order=info)
    return run


@pytest.fixture
def fake_sites(monkeypatch):
    monkeypatch.setattr(worker.registry, "get", lambda slug: type("I", (), {"path": slug})())


@pytest.mark.django_db(transaction=True)
def test_repeated_browser_start_failures_pause_the_run_and_resume_retries(fake_sites, monkeypatch):
    run = make_run(6)
    ran = []

    def fail(path, *a, **kwargs):
        ran.append(path)
        return result("failed", START_FAIL)

    monkeypatch.setattr(worker.runner, "run_scraper", fail)
    worker.process_run(run.id)
    run.refresh_from_db()
    assert ran == ["s0", "s1", "s2"] and run.status == "paused"
    assert "Chromium would not start 3 times" in run.pause_note and "Resume" in run.pause_note
    assert list(run.sites.values_list("status", flat=True)) == ["pending"] * 6  # failed ones go back to pending
    monkeypatch.setattr(worker.runner, "run_scraper", lambda *a, **kwargs: result())
    assert worker.resume_run(run.id)
    worker._threads[run.id].join(20)
    run.refresh_from_db()
    assert run.status == "complete" and run.pause_note == ""
    assert set(run.sites.values_list("status", flat=True)) == {"completed"}


@pytest.mark.django_db(transaction=True)
def test_scattered_browser_failures_do_not_pause(fake_sites, monkeypatch):
    run = make_run(6)
    outcomes = iter([START_FAIL, "", START_FAIL, "", START_FAIL, ""])
    monkeypatch.setattr(
        worker.runner,
        "run_scraper",
        lambda *a, **kwargs: (lambda note: result("failed", note) if note else result())(next(outcomes)),
    )
    worker.process_run(run.id)
    run.refresh_from_db()
    assert run.status == "complete" and run.pause_note == ""


def test_status_api_reports_pause_note(db, client):
    run = ScraperRun.objects.create(status="paused", pause_note="why")
    assert client.get(f"/api/runs/{run.id}/status/").json()["run"]["pause_note"] == "why"


def test_starting_a_run_while_one_is_running_opens_that_run(db, client, monkeypatch):
    profile = Profile.current()
    profile.data = {"STATE": "Minnesota"}
    profile.complete = True
    profile.save()
    started = []
    monkeypatch.setattr(worker, "start_run", lambda run_id: started.append(run_id))
    active = ScraperRun.objects.create(status="running")
    response = csrf_post(client, "/summary/", {"mode": "dry"})
    assert response["Location"] == f"/runs/{active.id}/" and not started and ScraperRun.objects.count() == 1
    active.status = "complete"
    active.save()
    response = csrf_post(client, "/summary/", {"mode": "dry"})
    assert len(started) == 1 and ScraperRun.objects.count() == 2


def test_export_page_says_whether_debug_logs_are_included(db, client, monkeypatch):
    run = ScraperRun.objects.create(status="complete")
    SiteRunStatus.objects.create(run=run, slug="a", display_name="a", status="failed", note="bad")
    debuglog.write_run(run.id)
    assert "not</strong> included" in client.get(f"/export/?run={run.id}").content.decode()
    monkeypatch.setenv("BROKER_POKER_DEV", "1")
    assert f"2 debug log files of run {run.id}" in client.get(f"/export/?run={run.id}").content.decode()
    # no run given in dev mode: the latest run's logs are used, in the page and in the zip
    assert f"of run {run.id}" in client.get("/export/").content.decode()
    archive = csrf_post(client, "/export/", {"plaintext": "on"}).content
    assert "debug_logs/a.log" in zipfile.ZipFile(io.BytesIO(archive)).namelist()


def test_dev_live_demo_is_developer_only_and_creates_a_run(db, client, monkeypatch):
    started = []
    monkeypatch.setattr(worker, "start_run", lambda run_id: started.append(run_id))
    assert csrf_post(client, "/dev/live-demo/").status_code == 404
    assert client.get("/dev/captcha-demo/").status_code == 404
    monkeypatch.setenv("BROKER_POKER_DEV", "1")
    response = csrf_post(client, "/dev/live-demo/")
    run = ScraperRun.objects.get()
    assert response.status_code == 302 and started == [run.id]
    site = run.sites.get()
    assert site.slug == worker.DEMO_SLUG and site.needs_human
    assert worker._demo_info().path.exists()
    html = client.get("/dev/captcha-demo/").content.decode()
    assert 'id="captchaimg"' in html and 'id="captchaCode"' in html


@pytest.mark.django_db(transaction=True)
def test_abandon_stops_a_live_run_and_closes_it(fake_sites, monkeypatch, client):
    import threading
    import time

    run = make_run(4)
    started = threading.Event()

    def slow(path, env, cwd, no_human, timeout, on_wait, should_cancel):
        started.set()
        for _ in range(200):  # like the real runner: poll for cancellation
            if should_cancel():
                return result("failed", "cancelled")
            time.sleep(0.05)
        return result()

    monkeypatch.setattr(worker.runner, "run_scraper", slow)
    worker.start_run(run.id)
    assert started.wait(5)
    response = csrf_post(client, f"/api/runs/{run.id}/abandon/", {})
    assert response.status_code == 200
    run.refresh_from_db()
    assert run.status == "cancelled" and run.finished_at
    assert not worker._threads[run.id].is_alive()
    assert set(run.sites.values_list("status", flat=True)) == {"failed", "skipped"}
    assert run.sites.filter(status="skipped").count() == 3
    assert csrf_post(client, f"/api/runs/{run.id}/abandon/", {}).status_code == 200  # idempotent


def test_abandon_a_paused_run_with_no_worker(db, client):
    run = make_run(3)
    SiteRunStatus.objects.filter(run=run, slug="s0").update(status="completed")
    ScraperRun.objects.filter(pk=run.id).update(status="paused")
    assert csrf_post(client, f"/api/runs/{run.id}/abandon/", {}).status_code == 200
    run.refresh_from_db()
    assert run.status == "cancelled"
    assert sorted(run.sites.values_list("status", flat=True)) == ["completed", "skipped", "skipped"]
    assert csrf_post(client, "/api/runs/999/abandon/", {}).status_code == 404


def test_restart_leaves_an_interrupted_run_paused_not_running(db, monkeypatch):
    started = []
    monkeypatch.setattr(worker, "start_run", lambda run_id: started.append(run_id))
    run = make_run(2)
    ScraperRun.objects.filter(pk=run.id).update(status="running")
    SiteRunStatus.objects.filter(run=run, slug="s0").update(status="in_progress")
    worker.recover_interrupted()
    run.refresh_from_db()
    assert run.status == "paused" and "Resume" in run.pause_note and "abandon" in run.pause_note and not started
    assert run.sites.get(slug="s0").status == "failed" and run.sites.get(slug="s1").status == "pending"


def test_welcome_links_to_an_unfinished_run(db, client):
    assert "Open it" not in client.get("/").content.decode()
    run = ScraperRun.objects.create(status="paused")
    html = client.get("/").content.decode()
    assert f"Run {run.id} is paused" in html and f"/runs/{run.id}/" in html
    ScraperRun.objects.filter(pk=run.id).update(status="cancelled")
    assert "Open it" not in client.get("/").content.decode()


@pytest.mark.django_db(transaction=True)
def test_cannot_complete_fails_the_site_and_the_run_moves_on(fake_sites, monkeypatch, client):
    import threading
    import time

    from app.runs.models import CaptchaSession

    run = make_run(2)
    calls = []

    def scraper(path, env, cwd, no_human, timeout, on_wait, should_cancel):
        calls.append(path)
        if path == "s0":  # hits a CAPTCHA; the user presses "Cannot complete" while it waits

            def press():
                time.sleep(0.4)
                session = CaptchaSession.objects.get(site_run__slug="s0")
                assert csrf_post(client, f"/api/runs/{run.id}/captcha/{session.id}/giveup/", {}).status_code == 200

            threading.Thread(target=press).start()
            assert on_wait("Solve it", "continue") is None
            return result("failed", "no answer received")
        return result()

    monkeypatch.setattr(worker.runner, "run_scraper", scraper)
    worker.process_run(run.id)
    run.refresh_from_db()
    first_site, second_site = run.sites.get(slug="s0"), run.sites.get(slug="s1")
    assert calls == ["s0", "s1"] and run.status == "complete"
    assert first_site.status == "failed" and first_site.note.startswith("Cannot complete")
    assert second_site.status == "completed"
    session = CaptchaSession.objects.get()
    assert session.status == "gave_up"
    assert (
        csrf_post(client, f"/api/runs/{run.id}/captcha/{session.id}/giveup/", {}).status_code == 409
    )  # already handled
    assert (debuglog.run_dir(run.id) / "s0.log").read_text().startswith("Cannot complete")
