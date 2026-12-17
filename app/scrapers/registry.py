"""Static scraper registry. Scrapers are NEVER imported (each ends in a bare
``asyncio.run(main())``); we parse them with ``ast`` and read the broker checklist sections
for each broker's inclusion status. The broker data itself lives with the scrapers, in ``src/dsar``."""

from __future__ import annotations

import ast
import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app import paths
from app.profiles.env_mapping import RIGHT_KEYS

ALL_RIGHTS = frozenset(RIGHT_KEYS)

SECTION_STATUS = {
    "Automated sites": "automated",
    "Sites that cannot be automated": "not_automatable",
    "Sites requiring a manual record lookup first": "manual_lookup",
    "Sites to retry later": "retry_later",
}
STATUS_REASON = {
    "not_automatable": "Cannot be automated (bot wall, dead site, or manual-only process).",
    "manual_lookup": "Requires finding your own record on the site first.",
    "retry_later": "Not reliably automatable yet.",
}


@dataclass(frozen=True)
class ScraperInfo:
    slug: str
    display_name: str
    path: Path
    urls: tuple = ()
    needs_human: bool = False
    status: str = "automated"  # automated | not_automatable | manual_lookup | retry_later
    note: str = ""
    rights: frozenset = ALL_RIGHTS  # the rights the broker's form offers

    @property
    def runnable(self) -> bool:
        return self.status == "automated"

    @property
    def skip_reason(self) -> str:
        return STATUS_REASON.get(self.status, "")


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _domain_key(domain: str) -> str:
    domain = domain.lower().removeprefix("www.")
    return _normalize(domain.rsplit(".", 1)[0] if "." in domain else domain)


def parse_readme_statuses(checklist_text: str) -> dict[str, tuple[str, str]]:
    """{normalized-domain-key: (status, domain)} from the broker checklist sections."""
    statuses: dict[str, tuple[str, str]] = {}
    status = None
    for line in checklist_text.splitlines():
        if line.startswith("## "):
            status = SECTION_STATUS.get(line[3:].strip())
            continue
        if line.startswith("# "):
            status = None
            continue
        entry = re.match(r"- \[[ x]\] (\S+)", line)
        if entry and status:
            statuses[_domain_key(entry.group(1))] = (status, entry.group(1))
    return statuses


def load_restricted_rights(path: Path | None = None) -> dict[str, frozenset]:
    """{slug: rights} for the brokers that offer fewer than all of them."""
    path = path or paths.RESTRICTED_RIGHTS
    restricted = json.loads(path.read_text(encoding="utf-8"))["restricted"]
    return {slug: frozenset(rights) for slug, rights in restricted.items()}


def analyze_source(source: str) -> tuple[tuple, bool]:
    """(module-level http URL string constants, calls input())."""
    tree = ast.parse(source)
    urls, needs_human = [], False
    for node in tree.body:
        if (
            isinstance(node, ast.Assign)
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
            and node.value.value.startswith("http")
        ):
            urls.append(node.value.value)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "input":
            needs_human = True
            break
    return tuple(urls), needs_human


# The three caches: parsing hundreds of scrapers takes long enough to notice on every page load, and the files
# do not change while the app runs (restart it after editing a scraper). Each cache is keyed by the file
# locations, of which the app uses only one set; maxsize=4 leaves room for tests that point elsewhere.
@lru_cache(maxsize=4)
def _load(broker_sites: Path, checklist: Path) -> tuple[ScraperInfo, ...]:
    """Every scraper under ``broker_sites``, sorted by slug."""
    statuses = parse_readme_statuses(checklist.read_text(encoding="utf-8")) if checklist.exists() else {}
    restricted = load_restricted_rights()
    infos = []
    for path in sorted(broker_sites.glob("*/*_scraper.py")):
        slug = path.parent.name
        try:
            urls, needs_human = analyze_source(path.read_text(encoding="utf-8"))
        except SyntaxError:
            urls, needs_human = (), False
        status, domain = statuses.get(_normalize(slug), ("automated", slug))
        infos.append(
            ScraperInfo(
                slug=slug,
                display_name=domain,
                path=path,
                urls=urls,
                needs_human=needs_human,
                status=status,
                rights=restricted.get(slug, ALL_RIGHTS),
            )
        )
    return tuple(infos)


def all_scrapers(broker_sites: Path | None = None, checklist: Path | None = None) -> list[ScraperInfo]:
    return list(_load(broker_sites or paths.BROKER_SITES, checklist or paths.broker_checklist()))


@lru_cache(maxsize=4)
def _index(broker_sites: Path, checklist: Path) -> dict:
    """slug -> ScraperInfo, so looking up one site during a run is not a linear search."""
    return {info.slug: info for info in _load(broker_sites, checklist)}


def get(slug: str) -> ScraperInfo | None:
    return _index(paths.BROKER_SITES, paths.broker_checklist()).get(slug)
