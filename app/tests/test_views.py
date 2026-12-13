import json
from pathlib import Path

import pytest
from django.test import Client

from app.profiles.models import Profile
from app.runs.models import CaptchaSession, ScraperRun, SiteRunStatus
from app.submissions.models import SubmittedRequest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def client():
    return Client(enforce_csrf_checks=True)


def csrf_post(client, url, data=None, **kwargs):
    client.get("/import/")  # form page sets the csrf cookie
    token = client.cookies["csrftoken"].value
    return client.post(url, {**(data or {}), "csrfmiddlewaretoken": token}, **kwargs)


def test_pages_render(db, client):
    assert client.get("/").status_code == 200
    for kwargs in ("identity", "address", "contact", "optional", "rights", "captcha"):
        assert client.get(f"/setup/{kwargs}/").status_code == 200
    assert client.get("/history/").status_code == 200 and client.get("/import/").status_code == 200
    assert client.get("/setup/nope/").status_code == 404


def test_post_without_csrf_rejected(db, client):
    # The posted first name is only form data: this request deliberately has no CSRF token. The check matters
    # even though the app only listens on localhost, because any web page open in the browser can POST to it.
    assert client.post("/setup/identity/", {"FIRST_NAME": "x"}).status_code == 403


def test_setup_flow_saves_each_step_encrypted(db, client):
    response = csrf_post(client, "/setup/identity/", {"FIRST_NAME": "Jo", "LAST_NAME": "Doe"})
    assert response.status_code == 302 and response["Location"].endswith("/setup/address/")
    assert Profile.current().data["FIRST_NAME"] == "Jo"  # saved immediately
    assert csrf_post(client, "/setup/identity/", {"FIRST_NAME": ""}).status_code == 200  # validation
    csrf_post(client, "/setup/address/", {"ADDRESS": "1 Main", "CITY": "X", "STATE": "Minnesota", "ZIP_CODE": "55101"})
    csrf_post(client, "/setup/contact/", {"EMAIL": "a@b.co", "PHONE_NUMBER": "651-555-0100"})
    csrf_post(client, "/setup/optional/", {})
    assert csrf_post(client, "/setup/rights/", {}).status_code == 200  # at least one right required
    csrf_post(client, "/setup/rights/", {"rights": ["access", "delete"]})
    response = csrf_post(client, "/setup/captcha/", {"captcha_mode": "skip"})
    profile = Profile.current()
    assert (
        response["Location"] == "/summary/"
        and profile.complete
        and profile.delete_enabled
        and profile.captcha_mode == "skip"
    )
    assert profile.state == "Minnesota" and b"a@b.co" not in bytes(profile.encrypted_pii)
    site = client.get("/summary/")
    assert site.status_code == 200 and b"Practice run" in site.content and b"Batch 1" in site.content


def test_summary_requires_profile(db, client):
    assert client.get("/summary/").status_code == 302


def test_live_requires_confirmation(db, client):
    profile = Profile.current()
    profile.data = {"STATE": "Minnesota"}
    profile.complete = True
    profile.save()
    response = csrf_post(client, "/summary/", {"mode": "live"})
    assert response.status_code == 302 and ScraperRun.objects.count() == 0


def test_api_and_captcha_answer(db, client):
    run = ScraperRun.objects.create(status="running")
    site = SiteRunStatus.objects.create(run=run, slug="a", display_name="a.com", status="waiting_captcha")
    session = CaptchaSession.objects.create(site_run=site, kind="text", prompt="code")
    data = client.get(f"/api/runs/{run.id}/status/").json()
    assert data["waiting"]["captcha"]["id"] == session.id and data["counts"]["waiting_captcha"] == 1
    url = f"/api/runs/{run.id}/captcha/{session.id}/answer/"
    client.get(f"/runs/{run.id}/?live=1")
    token = client.cookies["csrftoken"].value
    headers = {"HTTP_X_CSRFTOKEN": token}
    assert client.post(url, json.dumps({"answer": ""}), content_type="application/json", **headers).status_code == 400
    assert (
        client.post(url, json.dumps({"answer": "xyz"}), content_type="application/json", **headers).status_code == 200
    )
    session.refresh_from_db()
    assert session.status == "answered" and session.answer == "xyz"
    assert (
        client.post(url, json.dumps({"answer": "again"}), content_type="application/json", **headers).status_code == 409
    )
    since = data["sites"][0]["updated_at"]
    assert client.get(f"/api/runs/{run.id}/status/", {"since": since}).json()["sites"] == []


def test_screenshot_path_traversal_blocked(db, client, tmp_path):
    from app import paths

    data = paths.runs_dir() / "run_1" / "a"
    data.mkdir(parents=True)
    (data / "ok.png").write_bytes(b"\x89PNG")
    (paths.runs_dir() / "run_1" / "secret.png").write_bytes(b"x")
    assert client.get("/runs/1/shot/a/ok.png").status_code == 200
    assert client.get("/runs/1/shot/a/../secret.png").status_code == 404
    assert client.get("/runs/1/shot/a/%2e%2e/secret.png").status_code == 404


def test_export_import_via_views(db, client):
    profile = Profile.current()
    profile.data = {"EMAIL": "a@b.co", "STATE": "Iowa"}
    profile.complete = True
    profile.save()
    response = csrf_post(client, "/export/", {"password": "longenough"})
    assert response.status_code == 200 and response["Content-Type"] == "application/zip"
    assert csrf_post(client, "/export/", {"password": "short"}).status_code == 200
    Profile.objects.all().delete()
    from django.core.files.uploadedfile import SimpleUploadedFile

    upload = SimpleUploadedFile("e.zip", response.content)
    rejected = csrf_post(client, "/import/", {"file": upload, "password": "wrong"})
    assert b"Wrong password" in rejected.content
    accepted = csrf_post(
        client, "/import/", {"file": SimpleUploadedFile("e.zip", response.content), "password": "longenough"}
    )
    assert accepted.status_code == 302 and Profile.current().data["EMAIL"] == "a@b.co"


def test_history_reset_and_reminders(db, client):
    SubmittedRequest.objects.create(slug="zzz")
    assert csrf_post(client, "/history/", {"slug": "zzz"}).status_code == 302
    assert SubmittedRequest.objects.count() == 0
    run = ScraperRun.objects.create(status="complete", dry_run=False)
    SiteRunStatus.objects.create(run=run, slug="a", display_name="a.com", status="completed", rights_used=["access"])
    SiteRunStatus.objects.create(
        run=run, slug="b", display_name="b.com", status="completed", rights_used=["access", "delete"]
    )
    calendar = client.get(f"/runs/{run.id}/reminders.ics").content.decode()
    assert "a.com" in calendar and "b.com" not in calendar


def test_api_posts_enforce_csrf(db, client):
    run = ScraperRun.objects.create(status="running")
    response = client.post(f"/api/runs/{run.id}/cancel/", "{}", content_type="application/json")
    assert response.status_code == 403
    run.refresh_from_db()
    assert not run.cancel_requested


def test_rights_are_individually_selectable(db, client):
    csrf_post(client, "/setup/rights/", {"rights": ["opt_out"]})
    profile = Profile.current()
    assert profile.rights == ["opt_out"] and not profile.delete_enabled and profile.active_rights() == ["opt_out"]


def test_multiple_maids_saved(db, client):
    csrf_post(client, "/setup/optional/", {"ADVERTISING_IDS": ["aaa", "", "bbb"]})
    data = Profile.current().data
    assert data["ADVERTISING_IDS"] == ["aaa", "bbb"]


def test_2captcha_key_required_and_stored_encrypted(db, client):
    assert csrf_post(client, "/setup/captcha/", {"captcha_mode": "2captcha"}).status_code == 200
    csrf_post(client, "/setup/captcha/", {"captcha_mode": "2captcha", "twocaptcha_api_key": "SECRETKEY"})
    profile = Profile.current()
    assert profile.twocaptcha_key == "SECRETKEY" and b"SECRETKEY" not in bytes(profile.encrypted_twocaptcha_key)


def test_chromium_gate(db, client, monkeypatch):
    monkeypatch.setenv("CHROMIUM_LOCATION", "/nonexistent")
    monkeypatch.setattr("shutil.which", lambda name: None)
    monkeypatch.setattr("os.path.exists", lambda profile: False)
    assert client.get("/").status_code == 302 and client.get("/").url == "/chromium/"


def test_dev_reset(db, client, monkeypatch):
    profile = Profile.current()
    profile.data = {"FIRST_NAME": "x"}
    profile.save()
    assert csrf_post(client, "/dev-reset/").status_code == 404
    monkeypatch.setenv("BROKER_POKER_DEV", "1")
    csrf_post(client, "/dev-reset/")
    assert Profile.current().data == {}


def test_export_debug_logs_only_in_dev_mode(db, client, monkeypatch):
    import io
    import zipfile

    from app.runs import debuglog

    run = ScraperRun.objects.create(status="complete")
    SiteRunStatus.objects.create(run=run, slug="a", display_name="a", status="failed", note="bad")
    debuglog.write_run(run.id)

    def names():
        response = csrf_post(client, "/export/", {"run_id": run.id, "plaintext": "on"})
        return zipfile.ZipFile(io.BytesIO(response.content)).namelist()

    assert not [name for name in names() if name.startswith("debug_logs/")]
    monkeypatch.setenv("BROKER_POKER_DEV", "1")
    assert {"debug_logs/results.json", "debug_logs/a.log"} <= set(names())
