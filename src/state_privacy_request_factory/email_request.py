"""Builds the privacy-request email for the user's state: cites that state's law (from
state_privacy_data.json) and asks only for the rights the user chose and the law grants."""

from __future__ import annotations

from src.state_privacy_request_factory.state_privacy_data import StateInfo, UnknownStateError, get_state_info

# In the order the brokers are asked to carry them out: deletion has to come last.
_REQUESTS = {
    "access": "Send me a copy of my personal and related information that you have in your systems",
    "list_of_third_parties": "Send me a list of all third parties to whom you have disclosed my personal data",
    "opt_out": "Opt me out of the processing of my personal data for targeted advertising, the sale of "
    "personal data, and profiling",
    "delete": "Delete my personal data from your systems",
}


def _state_info(state_name: str) -> StateInfo | None:
    try:
        return get_state_info(state_name)
    except UnknownStateError:
        return None


def subject(state_name: str) -> str:
    info = _state_info(state_name)
    return f"{info.law_name} Request" if info and info.has_privacy_law else "Personal Data Privacy Request"


def requested_rights(state_name: str, rights) -> list[str]:
    """The chosen rights to put in the email. A state without a privacy law grants none, so everything chosen
    is requested (some brokers honor it anyway)."""
    info = _state_info(state_name)
    return [
        right
        for right in _REQUESTS
        if right in rights and (not (info and info.has_privacy_law) or right in info.rights)
    ]


def body(state_name: str, rights, identifiers: dict[str, str]) -> str:
    """``identifiers``: label -> value, listed in the order given. The sender's name is ``identifiers["Name"]``."""
    info = _state_info(state_name)
    has_law = bool(info and info.has_privacy_law)
    chosen = requested_rights(state_name, rights)
    if has_law:
        opening = f"I am contacting you to exercise the consumer data rights provided to me by the {info.law_name}."
    else:
        opening = "I am contacting you to make the following request about my personal data."
    lines = ["Hello,", "", opening, ""]
    if "delete" in chosen and len(chosen) > 1:
        lines.append("Specifically, I request that you do the following, in this order (you must delete data LAST):")
    else:
        lines.append("Specifically, I request that you do the following:")
    for number, right in enumerate(chosen, start=1):
        lines.append(f"{number}. {_REQUESTS[right]}")
        cite = (info.right_citations.get(right) or info.statute_cite) if has_law else None
        if cite:
            lines.append(f"  - {cite}")
    lines += ["", "Personal identifiers:"]
    lines += [f"{label}: {value}" for label, value in identifiers.items()]
    lines += ["", "Thank you,", "", identifiers.get("Name", "")]
    return "\n".join(lines).rstrip() + "\n"
