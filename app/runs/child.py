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

from app.runs import protocol


# Headless Chromium announces itself as "HeadlessChrome" in its user agent, which bot walls (Cloudflare) key on.
# Headless runs present as a normal desktop Chrome instead; BROKER_POKER_USER_AGENT overrides this.
HEADLESS_USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36"


def _emit(event: dict) -> None:
    print(protocol.encode(event), flush=True)


def _kind(prompt: str) -> str:
    p = prompt.lower()
    return "text" if re.search(r"code|text|answer", p) and "press" not in p else "continue"


def _input(prompt=""):
    prompt = str(prompt)
    if os.environ.get("BP_NO_HUMAN") == "1":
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
    dotenv.load_dotenv = lambda *a, **k: False  # never read a developer .env
    builtins.input = _input
    from pydoll.browser.options import ChromiumOptions
    orig = ChromiumOptions.__init__
    headless = os.environ.get("BP_HEADLESS") == "1"

    def patched(self, *a, **k):
        orig(self, *a, **k)
        self.start_timeout = 30  # snap/flatpak Chromium can take well over pydoll's 10 s default on a cold start
        if headless:
            self.add_argument("--headless=new")
            self.add_argument("--user-agent=" + (os.environ.get("BROKER_POKER_USER_AGENT") or HEADLESS_USER_AGENT))
            if os.environ.get("BP_DEBUG_PORT"):  # live CAPTCHA view: a desktop-sized page, not the 800x600 default
                self.add_argument("--window-size=1280,900")
    ChromiumOptions.__init__ = patched
    port = os.environ.get("BP_DEBUG_PORT")
    if port:  # lets the app attach to this browser for the live CAPTCHA view (localhost only)
        from pydoll.browser.chromium import Chrome
        orig_chrome = Chrome.__init__

        def chrome_init(self, options=None, connection_port=None):
            orig_chrome(self, options=options, connection_port=connection_port or int(port))
        Chrome.__init__ = chrome_init
    sys.argv = [scraper]
    sys.path.insert(0, os.path.dirname(os.path.abspath(scraper)))
    runpy.run_path(scraper, run_name="__main__")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
