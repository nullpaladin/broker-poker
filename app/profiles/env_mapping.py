"""Profile data -> the environment variables SuperScraper reads at class-definition time.
Every variable is set explicitly (blank when unknown) so a developer's .env can never leak
into a run: load_dotenv() does not override variables that already exist."""
from __future__ import annotations

import os

# Profile/SuperScraper field names (SuperScraper reads these from the environment).
PROFILE_FIELDS = [
    "FIRST_NAME", "LAST_NAME", "EMAIL", "ADDRESS", "ADDRESS_LINE_TWO", "CITY", "STATE",
    "ZIP_CODE", "DATE_OF_BIRTH", "LAST_FOUR_SSN", "PHONE_NUMBER", "LINKEDIN_URL",
    "FACEBOOK_URL", "TWITTER_URL", "INSTAGRAM_URL", "JOB_TITLE", "COMPANY_NAME", "ADVERTISING_ID",
]
REQUIRED = ["FIRST_NAME", "LAST_NAME", "EMAIL", "ADDRESS", "CITY", "STATE", "ZIP_CODE", "PHONE_NUMBER"]
FIELD_LABELS = {
    "FIRST_NAME": "First name", "LAST_NAME": "Last name", "EMAIL": "Email", "ADDRESS": "Street address",
    "ADDRESS_LINE_TWO": "Address line 2", "CITY": "City", "STATE": "State", "ZIP_CODE": "ZIP code",
    "DATE_OF_BIRTH": "Date of birth (DD/MM/YYYY)", "LAST_FOUR_SSN": "Last 4 of SSN", "PHONE_NUMBER": "Phone number",
    "LINKEDIN_URL": "LinkedIn URL", "FACEBOOK_URL": "Facebook URL", "TWITTER_URL": "Twitter/X URL",
    "INSTAGRAM_URL": "Instagram URL", "JOB_TITLE": "Job title", "COMPANY_NAME": "Company",
    "ADVERTISING_ID": "Mobile advertising ID (MAID)",
}
# Variables that must never be inherited from the launching shell / .env.
_ALWAYS_BLANK = ["TWO_CAPTCHA_API_KEY", "2CAPTCHA_API_KEY", "REQUEST_DETAILS"]


_found_chromium = ""  # last browser found by the PATH / common-location search


def find_chromium() -> str:
    """An existing CHROMIUM_LOCATION, else the first Chrome/Chromium found on PATH or in common
    install paths (including snap, which is often missing from a GUI-launched PATH). "" if none."""
    configured = os.environ.get("CHROMIUM_LOCATION", "")
    if configured and os.path.exists(configured):
        return configured
    global _found_chromium
    if _found_chromium and os.path.exists(_found_chromium):
        return _found_chromium
    _found_chromium = _search_chromium()
    return _found_chromium


def _search_chromium() -> str:
    import shutil
    for name in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    for p in ("/snap/bin/chromium", "/usr/bin/chromium", "/usr/bin/chromium-browser",
              "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if os.path.exists(p):
            return p
    return ""


RIGHTS = [("access", "RIGHT_TO_ACCESS", "Right to access", "Get a copy of the data a broker holds about you."),
          ("opt_out", "RIGHT_TO_OPT_OUT", "Right to opt out", "Stop the broker selling or sharing your data."),
          ("list_of_third_parties", "RIGHT_TO_LIST_OF_THIRD_PARTIES", "Right to a list of third parties",
           "Learn who your data was disclosed to."),
          ("delete", "RIGHT_TO_DELETE", "Right to delete", "Permanently erase your data. This is permanent.")]
RIGHT_KEYS = [r[0] for r in RIGHTS]


def maids(data: dict) -> list[str]:
    """All mobile advertising IDs (a legacy single ADVERTISING_ID is honored)."""
    ids = data.get("ADVERTISING_IDS")
    if ids is None:
        ids = [data.get("ADVERTISING_ID") or ""]
    return [i.strip() for i in ids if i and i.strip()]


def provided_fields(data: dict) -> list[str]:
    return [k for k in PROFILE_FIELDS if (maids(data) if k == "ADVERTISING_ID" else (data.get(k) or "").strip())]


def profile_to_env(data: dict, *, dry_run: bool, delete: bool, headless: bool,
                   base_env: dict | None = None, rights: list | None = None,
                   twocaptcha_key: str = "") -> dict:
    env = dict(base_env if base_env is not None else os.environ)
    for k in PROFILE_FIELDS:
        env[k] = (data.get(k) or "").strip()
    for k in _ALWAYS_BLANK:
        env.pop(k, None)
    env["DRY_RUN"] = "True" if dry_run else "False"
    env["REMOVE_INFORMATION"] = "True" if delete else "False"
    env["HEADLESS_BROWSER_MODE"] = "True" if headless else "False"
    if rights is None:
        rights = ["access", "opt_out", "list_of_third_parties"] + (["delete"] if delete else [])
    env["RIGHTS_TO_EXERCISE"] = ",".join(r[1] for r in RIGHTS if r[0] in rights)
    ids = maids(data)
    env["ADVERTISING_ID"] = ids[0] if ids else ""
    env["ADVERTISING_IDS"] = ",".join(ids)
    if twocaptcha_key:
        env["2CAPTCHA_API_KEY"] = twocaptcha_key
    env["HEALTH_CHECK"] = "False"
    env["BP_HEADLESS"] = "1" if headless else "0"
    env["CHROMIUM_LOCATION"] = find_chromium()
    return env


def import_dotenv(path) -> dict:
    """Read a .env file into a profile dict (quoted values and trailing comments handled)."""
    out = {}
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip()
        if v and v[0] in "\"'" and v.count(v[0]) >= 2:
            v = v[1:v.index(v[0], 1)]
        else:
            v = v.split(" #")[0].strip()
        if k in PROFILE_FIELDS:
            out[k] = v
    return out
