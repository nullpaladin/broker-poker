"""Filesystem locations. Data lives outside the repo so profiles are never committed."""

import os
import secrets
from pathlib import Path

from platformdirs import user_data_dir

REPO_ROOT = Path(__file__).resolve().parent.parent
BROKER_SITES = REPO_ROOT / "src" / "dsar" / "broker_sites"
RESTRICTED_RIGHTS = REPO_ROOT / "src" / "dsar" / "restricted_rights.json"


def broker_checklist() -> Path:
    """The per-broker status checklist: SITES.md once it exists (PR #54 moves it there), else the README."""
    sites = REPO_ROOT / "SITES.md"
    return sites if sites.exists() else REPO_ROOT / "README.md"


def data_dir() -> Path:
    directory = Path(os.environ.get("BROKER_POKER_DATA_DIR") or user_data_dir("broker-poker"))
    directory.mkdir(parents=True, exist_ok=True)
    try:
        directory.chmod(0o700)
    except OSError:
        pass
    return directory


def runs_dir() -> Path:
    directory = data_dir() / "runs"
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def _secret_file(name: str, make) -> bytes:
    path = data_dir() / name
    if not path.exists():
        path.write_bytes(make())
        try:
            path.chmod(0o600)
        except OSError:
            pass
    return path.read_bytes()


def django_secret_key() -> str:
    return _secret_file("django.key", lambda: secrets.token_hex(32).encode()).decode()


def fernet_key() -> bytes:
    from cryptography.fernet import Fernet

    return _secret_file("profile.key", Fernet.generate_key)


def debug_logs_dir() -> Path:
    """Project-root debug_logs/ (git-ignored) so users can attach logs to GitHub issues."""
    return Path(os.environ.get("BROKER_POKER_DEBUG_LOGS_DIR") or REPO_ROOT / "debug_logs")
