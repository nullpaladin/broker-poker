import threading
import time

import pytest

from app.runs import worker
from app.runs.models import ScraperRun, SiteRunStatus
from app.tests.test_views import csrf_post


@pytest.mark.django_db(transaction=True)
def test_pause_via_api_stops_after_current_site(client, monkeypatch):
    run = ScraperRun.objects.create()
    for n, s in enumerate("abc"):
        SiteRunStatus.objects.create(run=run, slug=s, display_name=s, order=n)
    monkeypatch.setattr(worker.registry, "get", lambda slug: type("I", (), {"path": slug})())
    ran = []

    def slow(path, *a, **k):
        ran.append(path)
        time.sleep(1)
        return type("R", (), {"status": "completed", "note": "", "warnings": 0, "screenshots": [], "log_tail": ""})()
    monkeypatch.setattr(worker.runner, "run_scraper", slow)
    t = threading.Thread(target=worker.process_run, args=(run.id,))
    t.start()
    time.sleep(0.4)
    r = csrf_post(client, f"/api/runs/{run.id}/pause/")
    assert r.status_code == 200, r.content
    t.join()
    run.refresh_from_db()
    assert ran == ["a"] and run.status == "paused"
