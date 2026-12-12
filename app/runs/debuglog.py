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
    """Rewrite the run's logs from the database. Safe to call repeatedly; never raises (logging must not break a run)."""
    try:
        run = ScraperRun.objects.get(pk=run_id)
        d = run_dir(run_id)
        d.mkdir(parents=True, exist_ok=True)
        results = {}
        for s in run.sites.all():
            if s.status not in _STATUS:
                continue
            results[s.slug] = _STATUS[s.status]
            name = re.sub(r"[^\w.-]", "_", s.slug)
            if s.status == "failed":
                text = s.note or "(no error message)"
                if s.log_tail:
                    text += "\n\n--- scraper output (tail) ---\n" + s.log_tail
                (d / f"{name}.log").write_text(text + "\n", encoding="utf-8")
        (d / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass


def read_run_files(run_id: int) -> dict[str, bytes]:
    d = run_dir(run_id)
    return {f.name: f.read_bytes() for f in sorted(d.glob("*")) if f.is_file()} if d.is_dir() else {}
