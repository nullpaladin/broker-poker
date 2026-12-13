"""Profile data -> the environment variables SuperScraper reads at class-definition time.
Every variable is set explicitly (blank when unknown) so a developer's .env can never leak
into a run: load_dotenv() does not override variables that already exist."""

from __future__ import annotations

import os
import shutil

from app import config

# Profile field names. Apart from ADVERTISING_IDS (a list), each is also the environment variable
# SuperScraper reads.
PROFILE_FIELDS = [
    "FIRST_NAME",
    "LAST_NAME",
    "EMAIL",
    "ADDRESS",
    "ADDRESS_LINE_TWO",
    "CITY",
    "STATE",
    "ZIP_CODE",
    "DATE_OF_BIRTH",
    "LAST_FOUR_SSN",
    "PHONE_NUMBER",
    "LINKEDIN_URL",
    "FACEBOOK_URL",
    "TWITTER_URL",
    "INSTAGRAM_URL",
    "JOB_TITLE",
    "COMPANY_NAME",
    "ADVERTISING_IDS",
]
REQUIRED = ["FIRST_NAME", "LAST_NAME", "EMAIL", "ADDRESS", "CITY", "STATE", "ZIP_CODE", "PHONE_NUMBER"]
FIELD_LABELS = {
    "FIRST_NAME": "First name",
    "LAST_NAME": "Last name",
    "EMAIL": "Email",
    "ADDRESS": "Street address",
    "ADDRESS_LINE_TWO": "Address line 2",
    "CITY": "City",
    "STATE": "State",
    "ZIP_CODE": "ZIP code",
    "DATE_OF_BIRTH": "Date of birth (DD/MM/YYYY)",
    "LAST_FOUR_SSN": "Last 4 of SSN",
    "PHONE_NUMBER": "Phone number",
    "LINKEDIN_URL": "LinkedIn URL",
    "FACEBOOK_URL": "Facebook URL",
    "TWITTER_URL": "Twitter/X URL",
    "INSTAGRAM_URL": "Instagram URL",
    "JOB_TITLE": "Job title",
    "COMPANY_NAME": "Company",
    "ADVERTISING_IDS": "Mobile advertising IDs (MAIDs)",
}
# Variables that must never be inherited from the launching shell / .env.
_ALWAYS_BLANK = ["TWO_CAPTCHA_API_KEY", "2CAPTCHA_API_KEY", "REQUEST_DETAILS"]

# Chromium is what we ask users to install; Google Chrome also works, so it is the fallback.
# Either way pydoll starts the browser with a new temporary profile (--user-data-dir), so nothing
# is shared with the user's own browsing data.
# TODO: check the Windows paths on a real Windows machine (e.g. when the bootstrap script is written).
_BROWSER_SEARCH = [
    (
        ("chromium", "chromium-browser"),
        (
            "/snap/bin/chromium",
            "/usr/bin/chromium",
            "/usr/bin/chromium-browser",
            r"%LOCALAPPDATA%\Chromium\Application\chrome.exe",
            r"C:\Program Files\Chromium\Application\chrome.exe",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ),
    ),
    (
        ("google-chrome", "google-chrome-stable", "chrome"),
        (
            "/usr/bin/google-chrome",
            "/usr/bin/google-chrome-stable",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        ),
    ),
]

_found_chromium = ""  # last browser found by the PATH / common-location search


def find_chromium() -> str:
    """An existing CHROMIUM_LOCATION, else the first Chromium (then Chrome) found on PATH or in common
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
    for command_names, install_paths in _BROWSER_SEARCH:
        for command_name in command_names:
            found = shutil.which(command_name)
            if found:
                return found
        for install_path in map(os.path.expandvars, install_paths):
            if os.path.exists(install_path):
                return install_path
    return ""


RIGHTS = [
    ("access", "RIGHT_TO_ACCESS", "Right to access", "Get a copy of the data a broker holds about you."),
    ("opt_out", "RIGHT_TO_OPT_OUT", "Right to opt out", "Stop the broker selling or sharing your data."),
    (
        "list_of_third_parties",
        "RIGHT_TO_LIST_OF_THIRD_PARTIES",
        "Right to a list of third parties",
        "Learn who your data was disclosed to.",
    ),
    ("delete", "RIGHT_TO_DELETE", "Right to delete", "Permanently erase your data. This is permanent."),
]
RIGHT_KEYS = [key for key, *_ in RIGHTS]


def advertising_ids(data: dict) -> list[str]:
    """All of the profile's mobile advertising IDs, blanks dropped."""
    return [value.strip() for value in data.get("ADVERTISING_IDS") or [] if value and value.strip()]


def provided_fields(data: dict) -> list[str]:
    return [
        name
        for name in PROFILE_FIELDS
        if (advertising_ids(data) if name == "ADVERTISING_IDS" else (data.get(name) or "").strip())
    ]


def profile_to_env(
    data: dict,
    *,
    dry_run: bool,
    delete: bool,
    headless: bool,
    base_env: dict | None = None,
    rights: list | None = None,
    twocaptcha_key: str = "",
) -> dict:
    env = dict(base_env if base_env is not None else os.environ)
    for name in PROFILE_FIELDS:
        if name != "ADVERTISING_IDS":
            env[name] = (data.get(name) or "").strip()
    for name in _ALWAYS_BLANK:
        env.pop(name, None)
    env["DRY_RUN"] = "True" if dry_run else "False"
    env["REMOVE_INFORMATION"] = "True" if delete else "False"
    env["HEADLESS_BROWSER_MODE"] = "True" if headless else "False"
    if rights is None:
        rights = ["access", "opt_out", "list_of_third_parties"] + (["delete"] if delete else [])
    env["RIGHTS_TO_EXERCISE"] = ",".join(env_name for key, env_name, *_ in RIGHTS if key in rights)
    ids = advertising_ids(data)
    env["ADVERTISING_IDS"] = ",".join(ids)
    env["ADVERTISING_ID"] = ids[0] if ids else ""  # SuperScraper reads a single ID; give it the first
    if twocaptcha_key:
        env["2CAPTCHA_API_KEY"] = env["TWO_CAPTCHA_API_KEY"] = twocaptcha_key
    env["HEALTH_CHECK"] = "False"
    env[config.ENV_HEADLESS] = "1" if headless else "0"
    env["CHROMIUM_LOCATION"] = find_chromium()
    return env


def import_dotenv(path) -> dict:
    """Read a .env file into a profile dict (quoted values and trailing comments handled)."""
    profile = {}
    with open(path, encoding="utf-8") as env_file:
        lines = env_file.read().splitlines()
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name = name.strip()
        value = value.strip()
        if value and value[0] in "\"'" and value.count(value[0]) >= 2:
            value = value[1 : value.index(value[0], 1)]
        else:
            value = value.split(" #")[0].strip()
        if name in ("ADVERTISING_ID", "ADVERTISING_IDS"):  # .env uses the scrapers' name, comma-separated
            profile["ADVERTISING_IDS"] = advertising_ids({"ADVERTISING_IDS": value.split(",")})
        elif name in PROFILE_FIELDS:
            profile[name] = value
    return profile
