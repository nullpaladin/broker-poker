"""Child -> worker events: an event is a stdout line starting with PREFIX, followed by JSON.
Every other line is ordinary scraper log text."""

import json

# The ASCII "record separator" control character: scrapers do not print it, so their own output
# can never be mistaken for an event.
RECORD_SEPARATOR = "\x1e"
PREFIX = RECORD_SEPARATOR + "BROKER_POKER "
EXIT_NEEDS_HUMAN = 75


def encode(event: dict) -> str:
    return PREFIX + json.dumps(event)


def decode(line: str):
    """Return the event dict, or None if this is an ordinary log line."""
    if line.startswith(PREFIX):
        try:
            return json.loads(line[len(PREFIX) :])
        except ValueError:
            return None
    return None
