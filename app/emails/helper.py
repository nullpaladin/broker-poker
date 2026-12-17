"""Email-broker helper: batches of recipients + the request for the user's state, filled from the profile."""

from __future__ import annotations

from urllib.parse import quote

from app import paths
from app.profiles.env_mapping import advertising_ids
from src.state_privacy_request_factory import email_request

EMAIL_DIR = paths.REPO_ROOT / "src" / "dsar" / "emails"
BATCH_SIZE = 50


def recipients() -> list[str]:
    seen, addresses = set(), []
    for line in (EMAIL_DIR / "verified_email_list.txt").read_text(encoding="utf-8").splitlines():
        address = line.strip()
        if address and "@" in address and address.lower() not in seen:
            seen.add(address.lower())
            addresses.append(address)
    return addresses


def batches(size: int = BATCH_SIZE) -> list[list[str]]:
    addresses = recipients()
    return [addresses[start : start + size] for start in range(0, len(addresses), size)]


def subject(data: dict) -> str:
    return email_request.subject(data.get("STATE", ""))


def body(data: dict, rights: list) -> str:
    state_and_zip = f'{data.get("STATE", "")} {data.get("ZIP_CODE", "")}'.strip()
    address_parts = [data.get("ADDRESS"), data.get("ADDRESS_LINE_TWO"), data.get("CITY"), state_and_zip]
    identifiers = {
        "Name": f'{data.get("FIRST_NAME", "")} {data.get("LAST_NAME", "")}'.strip(),
        "Email": data.get("EMAIL", ""),
        "Phone Number": data.get("PHONE_NUMBER", ""),
        "Home Address": ", ".join(part for part in address_parts if part),
        "Mobile Advertising IDs": ", ".join(advertising_ids(data)),
    }
    return email_request.body(data.get("STATE", ""), rights, identifiers)


def mailto(batch: list[str], data: dict) -> str:
    # Recipients go in BCC so brokers can't see each other. Body is too long for a mailto: URL
    # in many clients, so it is copied separately.
    return f"mailto:?bcc={quote(','.join(batch), safe='@,')}&subject={quote(subject(data))}"
