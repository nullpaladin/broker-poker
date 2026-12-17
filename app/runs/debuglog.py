"""Per-run debug logs for bug reports: debug_logs/run_<id>/results.json (scraper -> succeeded|failed|skipped)
plus <scraper>.log (the error shown in the app) for each failed scraper."""

from __future__ import annotations

import json
import re

from app import paths
from app.runs.models import ScraperRun

_STATUS = {"completed": "succeeded", "failed": "failed", "skipped": "skipped"}


def run_dir(run_id: int):
    return paths.debug_logs_dir() / f"run_{run_id}"


def write_run(run_id: int) -> None:
    """Rewrite the run's logs from the database. Safe to call repeatedly; never raises (logging must not
    break a run)."""
    try:
        run = ScraperRun.objects.get(pk=run_id)
        directory = run_dir(run_id)
        directory.mkdir(parents=True, exist_ok=True)
        results = {}
        for site in run.sites.all():
            if site.status not in _STATUS:
                continue
            results[site.slug] = _STATUS[site.status]
            name = re.sub(r"[^\w.-]", "_", site.slug)
            if site.status == "failed":
                text = site.note or "(no error message)"
                if site.log_tail:
                    text += "\n\n--- scraper output (tail) ---\n" + site.log_tail
                (directory / f"{name}.log").write_text(text + "\n", encoding="utf-8")
        (directory / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass


def read_run_files(run_id: int) -> dict[str, bytes]:
    directory = run_dir(run_id)
    if not directory.is_dir():
        return {}
    return {path.name: path.read_bytes() for path in sorted(directory.glob("*")) if path.is_file()}
