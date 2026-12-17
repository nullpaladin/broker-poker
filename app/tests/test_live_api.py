import pytest

from app.runs import livecapture, worker
from app.runs.models import CaptchaSession, ScraperRun, SiteRunStatus


def csrf_post(client, url, data):
    """JSON POST with the X-CSRFToken header, as run.js sends it."""
    client.get("/import/")
    return client.post(url, data, content_type="application/json", HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value)


@pytest.fixture
def waiting(db):
    run = ScraperRun.objects.create()
    site = SiteRunStatus.objects.create(
        run=run, slug="a", display_name="a", order=0, status="waiting_captcha", needs_human=True
    )
    session = CaptchaSession.objects.create(site_run=site, kind="continue", prompt="solve it")
    yield run, site, session
    livecapture.unregister(site.pk)


def test_view_404_without_live_browser(client, waiting):
    run, site, session = waiting
    assert client.get(f"/api/runs/{run.id}/sites/{site.id}/view/").status_code == 404


def test_status_reports_live_flag_and_view_returns_frame(client, waiting, monkeypatch):
    run, site, session = waiting
    data = client.get(f"/api/runs/{run.id}/status/").json()
    assert data["waiting"]["live"] is False and data["watch"] is None
    livecapture.register(site.pk, 12345)
    data = client.get(f"/api/runs/{run.id}/status/").json()
    assert data["waiting"]["live"] is True and data["watch"] == {"id": site.id, "name": "a"}
    seen = []

    def snap(port, full=False, known=""):
        seen.append(known)
        response_data = {"hash": "h1", "vx": 1, "vy": 2, "w": 30, "h": 20, "found": not full}
        if known != "h1":
            response_data["image"] = "QUJD"
        return response_data

    monkeypatch.setattr(livecapture, "snapshot", snap)
    data = client.get(f"/api/runs/{run.id}/sites/{site.id}/view/").json()
    assert (
        data["image"] == "data:image/jpeg;base64,QUJD"
        and data["found"] is True
        and data["vx"] == 1
        and data["hash"] == "h1"
    )
    data = client.get(f"/api/runs/{run.id}/sites/{site.id}/view/?h=h1").json()  # unchanged frame: no image again
    assert data["same"] is True and "image" not in data and seen == ["", "h1"]
    assert client.get(f"/api/runs/{run.id}/sites/{site.id}/view/?full=1").json()["found"] is False


def test_input_needs_csrf_and_is_forwarded(client, waiting, monkeypatch):
    run, site, session = waiting
    livecapture.register(site.pk, 12345)
    sent = []
    monkeypatch.setattr(livecapture, "send_input", lambda port, event: sent.append((port, event)))
    response = csrf_post(
        client, f"/api/runs/{run.id}/sites/{site.id}/input/", {"type": "click", "x": 3, "y": 4, "vx": 0, "vy": 0}
    )
    assert response.status_code == 200 and sent == [(12345, {"type": "click", "x": 3, "y": 4, "vx": 0, "vy": 0})]
    from django.test import Client  # no token -> rejected

    assert Client(enforce_csrf_checks=True).post(
        f"/api/runs/{run.id}/sites/{site.id}/input/", {"type": "key"}, content_type="application/json"
    ).status_code in (403, 401)


def test_input_errors_and_answered_session(client, waiting, monkeypatch):
    run, site, session = waiting
    livecapture.register(site.pk, 12345)

    def boom(port, event):
        raise livecapture.LiveViewError("nope")

    monkeypatch.setattr(livecapture, "send_input", boom)
    assert (
        csrf_post(client, f"/api/runs/{run.id}/sites/{site.id}/input/", {"type": "key", "key": "a"}).status_code == 502
    )
    SiteRunStatus.objects.filter(pk=site.pk).update(status="completed")  # no longer running: nothing to look at
    assert client.get(f"/api/runs/{run.id}/sites/{site.id}/view/").status_code == 404


@pytest.mark.django_db(transaction=True)
def test_human_site_without_display_runs_headless_with_debug_port(monkeypatch):
    monkeypatch.delenv("DISPLAY", raising=False)
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    monkeypatch.setattr(worker.sys, "platform", "linux")
    run = ScraperRun.objects.create()
    site = SiteRunStatus.objects.create(run=run, slug="a", display_name="a", order=0, needs_human=True)
    monkeypatch.setattr(worker.registry, "get", lambda slug: type("I", (), {"path": slug})())
    seen = {}

    def fake(path, env, *a, **kwargs):
        seen.update(env=env, port=livecapture.port_for(site.pk))
        return type("R", (), {"status": "completed", "note": "", "warnings": 0, "screenshots": [], "log_tail": ""})()

    monkeypatch.setattr(worker.runner, "run_scraper", fake)
    worker.process_run(run.id)
    assert seen["env"]["BROKER_POKER_HEADLESS"] == "1" and seen["env"]["BROKER_POKER_DEBUG_PORT"] == str(seen["port"])
    assert livecapture.port_for(site.pk) is None  # unregistered afterwards
    site.refresh_from_db()
    assert site.status == "completed"


def test_while_the_scraper_is_still_working_the_view_is_whole_page_and_read_only(client, waiting, monkeypatch):
    run, site, session = waiting
    SiteRunStatus.objects.filter(pk=site.pk).update(status="in_progress")  # not asking for a human yet
    livecapture.register(site.pk, 12345)
    fulls, sent = [], []
    monkeypatch.setattr(
        livecapture,
        "snapshot",
        lambda port, full=False, known="": fulls.append(full)
        or {"hash": "h", "vx": 0, "vy": 0, "w": 1, "h": 1, "found": True},
    )
    monkeypatch.setattr(livecapture, "send_input", lambda port, event: sent.append(event))
    assert client.get(f"/api/runs/{run.id}/sites/{site.id}/view/").status_code == 200
    assert fulls == [True]  # never jumps to a CAPTCHA box the scraper hasn't finished getting to
    response = csrf_post(client, f"/api/runs/{run.id}/sites/{site.id}/input/", {"type": "click", "x": 1, "y": 1})
    assert response.status_code == 409 and sent == []  # a stray click can't disturb the scraper
    SiteRunStatus.objects.filter(pk=site.pk).update(status="waiting_captcha")  # now it asked for you
    client.get(f"/api/runs/{run.id}/sites/{site.id}/view/")
    assert fulls[-1] is False
    assert (
        csrf_post(client, f"/api/runs/{run.id}/sites/{site.id}/input/", {"type": "click", "x": 1, "y": 1}).status_code
        == 200
        and len(sent) == 1
    )
