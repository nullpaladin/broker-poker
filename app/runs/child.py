"""Runs ONE scraper in this process: python -m app.runs.child <scraper.py>

Scrapers end in a bare ``asyncio.run(main())`` and read their config from the environment, so we
run them as ``__main__`` via runpy after: neutralising dotenv, routing ``input()`` pauses to the
parent over a sentinel-line protocol, and (optionally) forcing headless Chromium.
"""

import builtins
import os
import re
import runpy
import sys

from app import config
from app.runs import protocol


def _emit(event: dict) -> None:
    print(protocol.encode(event), flush=True)


def _kind(prompt: str) -> str:
    lowered = prompt.lower()
    return "text" if re.search(r"code|text|answer", lowered) and "press" not in lowered else "continue"


def _input(prompt=""):
    prompt = str(prompt)
    if os.environ.get(config.ENV_NO_HUMAN) == "1":
        _emit({"event": "needs_human", "prompt": prompt})
        sys.exit(protocol.EXIT_NEEDS_HUMAN)
    _emit({"event": "wait", "prompt": prompt, "kind": _kind(prompt)})
    line = sys.stdin.readline()
    if line == "":
        raise EOFError("app closed the pause channel")
    return line.rstrip("\r\n")


def main(argv) -> int:
    scraper = argv[1]
    import dotenv

    dotenv.load_dotenv = lambda *args, **kwargs: False  # never read a developer .env
    builtins.input = _input
    from pydoll.browser.options import ChromiumOptions

    original_options_init = ChromiumOptions.__init__
    headless = os.environ.get(config.ENV_HEADLESS) == "1"
    debug_port = os.environ.get(config.ENV_DEBUG_PORT)

    def options_init(self, *args, **kwargs):
        original_options_init(self, *args, **kwargs)
        self.start_timeout = config.BROWSER_START_TIMEOUT_SECONDS
        if headless:
            self.add_argument("--headless=new")
            self.add_argument("--user-agent=" + (os.environ.get(config.ENV_USER_AGENT) or config.HEADLESS_USER_AGENT))
            if debug_port:  # live CAPTCHA view: a large page, not the 800x600 default
                self.add_argument("--window-size=" + config.LIVE_VIEW_WINDOW_SIZE)

    ChromiumOptions.__init__ = options_init
    if debug_port:  # lets the app attach to this browser for the live CAPTCHA view (localhost only)
        from pydoll.browser.chromium import Chrome

        original_chrome_init = Chrome.__init__

        def chrome_init(self, options=None, connection_port=None):
            original_chrome_init(self, options=options, connection_port=connection_port or int(debug_port))

        Chrome.__init__ = chrome_init
    sys.argv = [scraper]
    sys.path.insert(0, os.path.dirname(os.path.abspath(scraper)))
    runpy.run_path(scraper, run_name="__main__")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
