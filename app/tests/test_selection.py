"""Rights-based skipping, ticking sites on/off, the not-submitted note and the always-show-scraper option."""
from pathlib import Path

import pytest

from app.profiles.models import Profile
from app.runs import livecapture, worker
from app.runs.models import ScraperRun, SiteRunStatus
from app.scrapers import registry, rights
from app.submissions.models import SubmittedRequest
from app.tests.test_live_api import csrf_post
from app.tests.test_robustness import result
from app.tests.test_views import csrf_post as form_post


def info(slug, human=False):
    return registry.ScraperInfo(slug=slug, display_name=slug, path=Path(f"/x/{slug}.py"), needs_human=human)


@pytest.fixture
def three_sites(monkeypatch):
    infos = [info("affinity_solutions"), info("kochava"), info("allrounder")]
    monkeypatch.setattr(worker.registry, "all_scrapers", lambda: infos)
    monkeypatch.setattr(worker.registry, "get", lambda slug: next(i for i in infos if i.slug == slug))


def profile_with(*rs):
    p = Profile.current()
    p.data, p.rights, p.complete = {"STATE": "Minnesota"}, list(rs), True
    p.save()
    return p


def test_rights_table_is_consistent():
    assert rights.site_rights("unknown-site") == rights.ALL
    assert rights.site_rights("affinity_solutions") == {"delete"}
    assert rights.RESTRICTED and all(v and v <= rights.ALL for v in rights.RESTRICTED.values())
    assert rights.unsupported_reason("affinity_solutions", ["access", "opt_out"]) == (
        "Skipped: this site only offers the right to delete, which you did not select.")
    assert rights.unsupported_reason("affinity_solutions", ["delete"]) == ""
    assert "opt out" in rights.unsupported_reason("kochava", ["access"])
    assert rights.unsupported_reason("allrounder", ["access"]) == ""


def test_sites_without_a_selected_right_are_skipped(db, three_sites):
    run = worker.create_run(profile_with("access", "opt_out"))
    by = {s.slug: s for s in run.sites.all()}
    assert by["affinity_solutions"].status == "skipped" and "right to delete" in by["affinity_solutions"].note
    assert by["kochava"].status == "pending" and by["allrounder"].status == "pending"
    run = worker.create_run(profile_with("access"))  # kochava only does opt-out
    assert {s.slug for s in run.sites.filter(status="skipped")} == {"affinity_solutions", "kochava"}
    run = worker.create_run(profile_with("delete"))
    assert {s.slug for s in run.sites.filter(status="skipped")} == {"kochava"}


def test_summary_page_shows_the_rights_skip(db, client, three_sites):
    profile_with("access")
    html = client.get("/summary/").content.decode()
    assert "only offers the right to delete" in html and 'name="site" value="allrounder"' in html
    assert 'name="site" value="kochava"' not in html  # skipped rows get no tick box


def test_summary_post_runs_only_the_ticked_sites_and_passes_the_debug_option(db, client, three_sites, monkeypatch):
    profile_with("access", "opt_out", "delete")
    started = []
    monkeypatch.setattr(worker, "start_run", lambda rid: started.append(rid))
    r = form_post(client, "/summary/", {"mode": "practice", "site_list": "1", "site": ["kochava"], "show_scraper": "on"})
    run = ScraperRun.objects.get()
    assert r.status_code == 302 and started == [run.id] and run.show_scraper
    assert {s.slug: s.selected for s in run.sites.all()} == {"affinity_solutions": False, "kochava": True, "allrounder": False}


@pytest.mark.django_db(transaction=True)
def test_unticked_sites_do_not_run_and_end_as_left_out(three_sites, monkeypatch):
    run = worker.create_run(profile_with("access", "opt_out", "delete"), selected_slugs=["allrounder"])
    ran = []
    monkeypatch.setattr(worker.runner, "run_scraper", lambda path, *a, **k: ran.append(str(path)) or result())
    worker.process_run(run.id)
    run.refresh_from_db()
    assert [Path(p).stem for p in ran] == ["allrounder"] and run.status == "complete"
    left = run.sites.get(slug="kochava")
    assert left.status == "skipped" and left.note == "Left out by you."


@pytest.mark.django_db(transaction=True)
def test_practice_runs_say_not_submitted(three_sites, monkeypatch):
    monkeypatch.setattr(worker.runner, "run_scraper", lambda *a, **k: result(note="1 form element(s) were not found."))
    run = worker.create_run(profile_with("access", "opt_out", "delete"))
    worker.process_run(run.id)
    notes = [s.note for s in run.sites.filter(status="completed")]
    assert notes and all(n.endswith(worker.NOT_SUBMITTED) for n in notes)
    assert all("were not found" in n for n in notes)  # the earlier note is kept


def test_select_api_only_while_paused_and_only_pending_sites(db, client, three_sites):
    run = worker.create_run(profile_with("access", "opt_out", "delete"))
    site = run.sites.get(slug="kochava")
    url = f"/api/runs/{run.id}/sites/{site.id}/select/"
    ScraperRun.objects.filter(pk=run.id).update(status="running")
    assert csrf_post(client, url, {"selected": False}).status_code == 409  # greyed out while running
    ScraperRun.objects.filter(pk=run.id).update(status="paused")
    before = client.get(f"/api/runs/{run.id}/status/").json()
    assert csrf_post(client, url, {"selected": False}).json() == {"ok": True, "selected": False}
    after = client.get(f"/api/runs/{run.id}/status/?since={max(s['updated_at'] for s in before['sites'])}").json()
    assert next(s for s in after["sites"] if s["id"] == site.id)["selected"] is False  # the change is in the polled delta
    assert after["counts"]["deselected"] == 1 and after["counts"]["pending"] == 2
    assert csrf_post(client, url, {"selected": True}).json()["selected"] is True
    SiteRunStatus.objects.filter(pk=site.pk).update(status="completed")
    assert csrf_post(client, url, {"selected": False}).status_code == 409  # finished sites are fixed


@pytest.mark.django_db(transaction=True)
def test_site_ticked_off_while_paused_is_skipped_on_resume(three_sites, monkeypatch, client):
    run = worker.create_run(profile_with("access", "opt_out", "delete"))
    ran = []

    def scraper(path, *a, **k):
        ran.append(Path(str(path)).stem)
        if len(ran) == 1:  # the user presses "pause after current site" during the first one
            ScraperRun.objects.filter(pk=run.id).update(pause_requested=True)
        return result()
    monkeypatch.setattr(worker.runner, "run_scraper", scraper)
    worker.process_run(run.id)
    run.refresh_from_db()
    assert run.status == "paused" and ran == ["affinity_solutions"]
    assert csrf_post(client, f"/api/runs/{run.id}/sites/{run.sites.get(slug='kochava').id}/select/", {"selected": False}).status_code == 200
    assert worker.resume_run(run.id)
    worker._threads[run.id].join(20)
    assert ran == ["affinity_solutions", "allrounder"]  # kochava was ticked off while paused
    assert run.sites.get(slug="kochava").status == "skipped" and run.sites.get(slug="kochava").note == "Left out by you."


@pytest.mark.django_db(transaction=True)
def test_show_scraper_option_runs_every_site_with_the_live_view(three_sites, monkeypatch):
    run = worker.create_run(profile_with("access", "opt_out", "delete"), show_scraper=True)
    seen = []

    def fake(path, env, *a, **k):
        site = SiteRunStatus.objects.get(run=run, slug=Path(str(path)).stem)
        seen.append((env["BP_HEADLESS"], env.get("BP_DEBUG_PORT") == str(livecapture.port_for(site.pk))))
        return result()
    monkeypatch.setattr(worker.runner, "run_scraper", fake)
    worker.process_run(run.id)
    assert seen and all(s == ("1", True) for s in seen)  # headless, with the debug port registered while it ran
    assert livecapture.port_for(run.sites.first().pk) is None


def test_duplicate_sites_start_unticked_and_a_ticked_one_is_sent_again(db, three_sites):
    SubmittedRequest.objects.create(slug="allrounder", run_id=1)
    run = worker.create_run(profile_with("access", "opt_out", "delete"), dry_run=False)
    s = run.sites.get(slug="allrounder")
    assert s.duplicate and not s.selected and "Tick it to send again" in s.note
    assert not run.sites.get(slug="kochava").duplicate
    run = worker.create_run(profile_with("access", "opt_out", "delete"), dry_run=False, selected_slugs=["allrounder"])
    assert run.sites.get(slug="allrounder").selected and run.sites.get(slug="allrounder").duplicate


def test_live_view_and_full_page_buttons_are_on_every_run_page(db, client):
    for show in (False, True):
        run = ScraperRun.objects.create(show_scraper=show)
        html = client.get(f"/runs/{run.id}/").content.decode()
        assert f"show:{'true' if show else 'false'}" in html
        assert html.index('id="abandon"') < html.index('class="sep"') < html.index('id="liveview"') < html.index('id="fullpage"')


def test_live_view_toggle_changes_what_the_next_site_does(db, client, three_sites):
    run = worker.create_run(profile_with("access", "opt_out", "delete"))
    assert client.get(f"/api/runs/{run.id}/status/").json()["run"]["show_scraper"] is False
    assert csrf_post(client, f"/api/runs/{run.id}/live/", {"on": True}).json()["show_scraper"] is True
    assert client.get(f"/api/runs/{run.id}/status/").json()["run"]["show_scraper"] is True
    assert csrf_post(client, f"/api/runs/{run.id}/live/", {"on": False}).json()["show_scraper"] is False


def test_run_page_assets_carry_a_version_and_the_divider_exists(db, client):
    run = ScraperRun.objects.create()
    html = client.get(f"/runs/{run.id}/").content.decode()
    assert "run.js?v=" in html and "app.css?v=" in html and 'id="divider"' in html and 'id="fullpage"' in html


def test_skip_api_is_debug_only_and_only_for_a_running_site(db, client, three_sites):
    plain = worker.create_run(profile_with("access", "opt_out", "delete"))
    debug = worker.create_run(profile_with("access", "opt_out", "delete"), show_scraper=True)
    p, d = plain.sites.get(slug="kochava"), debug.sites.get(slug="kochava")
    SiteRunStatus.objects.filter(pk__in=[p.pk, d.pk]).update(status="in_progress")
    assert csrf_post(client, f"/api/runs/{plain.id}/sites/{p.id}/skip/", {}).status_code == 409  # not a debug run
    SiteRunStatus.objects.filter(pk=d.pk).update(status="pending")
    assert csrf_post(client, f"/api/runs/{debug.id}/sites/{d.id}/skip/", {}).status_code == 409  # not running
    SiteRunStatus.objects.filter(pk=d.pk).update(status="waiting_captcha")  # also while it waits on a CAPTCHA
    assert csrf_post(client, f"/api/runs/{debug.id}/sites/{d.id}/skip/", {}).json() == {"ok": True}
    assert SiteRunStatus.objects.get(pk=d.pk).skip_requested


@pytest.mark.django_db(transaction=True)
def test_skipping_the_running_site_moves_on_to_the_next(three_sites, monkeypatch):
    run = worker.create_run(profile_with("access", "opt_out", "delete"), show_scraper=True)
    ran = []

    def scraper(path, env, cwd, *, should_cancel, **k):
        slug = Path(str(path)).stem
        ran.append(slug)
        if slug == "affinity_solutions":
            SiteRunStatus.objects.filter(run=run, slug=slug).update(skip_requested=True)  # the user clicks Skip
            assert should_cancel()  # the runner sees it and kills the scraper
            return worker.runner.SiteResult("failed", "cancelled", 0, [], "")
        return result()
    monkeypatch.setattr(worker.runner, "run_scraper", scraper)
    worker.process_run(run.id)
    s = run.sites.get(slug="affinity_solutions")
    assert s.status == "skipped" and "Skipped by you" in s.note and ran[0] == "affinity_solutions" and set(ran) == {"affinity_solutions", "kochava", "allrounder"}
    assert run.sites.get(slug="allrounder").status == "completed"


@pytest.mark.django_db(transaction=True)
def test_watch_only_debug_runs_do_not_wait_for_captchas(three_sites, monkeypatch):
    seen = {}

    def scraper(path, env, cwd, *, no_human, **k):
        seen[Path(str(path)).stem] = no_human
        return worker.runner.SiteResult("skipped", "Needs a human (CAPTCHA/verification) and skip mode is on.", 0, [], "")
    monkeypatch.setattr(worker.runner, "run_scraper", scraper)
    watch = worker.create_run(profile_with("access", "opt_out", "delete"), show_scraper=True, debug_solve=False)
    worker.process_run(watch.id)
    assert set(seen.values()) == {True} and "solving is turned off" in watch.sites.get(slug="kochava").note
    seen.clear()
    solve = worker.create_run(profile_with("access", "opt_out", "delete"), show_scraper=True)  # default: can solve
    worker.process_run(solve.id)
    assert set(seen.values()) == {False}


def test_summary_posts_the_debug_solve_option(db, client, three_sites, monkeypatch):
    profile_with("access", "opt_out", "delete")
    monkeypatch.setattr(worker, "start_run", lambda rid: None)
    form_post(client, "/summary/", {"mode": "practice", "show_scraper": "on"})
    assert ScraperRun.objects.get().debug_solve is False  # the box was left unticked
