"""Which rights a broker's form can exercise, so a run skips sites that cannot serve the user's chosen rights.

Scrapers do not declare this in code (the only right they see is delete, via REMOVE_INFORMATION), so it is
read from their header comments by hand and kept here, app-side: we never change a scraper to suit the app.
Only sites known to offer a restricted set are listed; every other site is assumed to take all four rights.
Add a site here when a scraper's header says it offers fewer. (Keys are the RIGHTS keys in env_mapping.)
"""
from app.profiles.env_mapping import RIGHTS

ALL = frozenset(r[0] for r in RIGHTS)
_LABEL = {r[0]: r[2].lower() for r in RIGHTS}

_DELETE = frozenset({"delete"})
_OPT_OUT = frozenset({"opt_out"})
_OPT_OUT_DELETE = frozenset({"opt_out", "delete"})

RESTRICTED: dict[str, frozenset] = {
    # deletion is the only thing the form does
    "affinity_solutions": _DELETE, "revenuebase": _DELETE, "spydailer": _DELETE,
    # opt-out only: no Access or Delete mechanism on the site
    "acxiom": _OPT_OUT, "allpeople": _OPT_OUT, "fourthwall": _OPT_OUT, "kochava": _OPT_OUT,
    "lakeb2b": _OPT_OUT, "mchdata": _OPT_OUT, "nextroll": _OPT_OUT, "outlogic": _OPT_OUT,
    "quad": _OPT_OUT, "quinstreet": _OPT_OUT, "vrtcal": _OPT_OUT,
    # opt-out and delete, but no Access
    "growinglibraries": _OPT_OUT_DELETE, "leadloft": _OPT_OUT_DELETE, "paramountdirectmarketing": _OPT_OUT_DELETE,
}


def site_rights(slug: str) -> frozenset:
    return RESTRICTED.get(slug, ALL)


def unsupported_reason(slug: str, selected) -> str:
    """"" when the site offers at least one selected right, else why it is skipped."""
    offered = site_rights(slug)
    if offered & set(selected):
        return ""
    names = " and ".join(_LABEL[k] for k in sorted(offered, key=list(ALL).index) if k in _LABEL)
    return f"Skipped: this site only offers the {names}, which you did not select."
