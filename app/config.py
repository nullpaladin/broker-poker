"""Settings that need occasional upkeep, and the names of the environment variables the app's
processes share. No Django imports: the scraper child process reads this too."""

# Headless Chromium announces itself as "HeadlessChrome" in its user agent, which bot walls (Cloudflare) key on.
# Headless runs present as a normal desktop Chrome instead. UPDATE THE MAJOR VERSION as new Chromium releases
# come out: an old version also looks suspicious. ENV_USER_AGENT overrides it without a code change.
HEADLESS_USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) " "Chrome/158.0.0.0 Safari/537.36"
)
# Headless window for the live view. Broker forms are usually several times taller than they are wide,
# so the window is taller than a desktop screen to show more of a page at once.
LIVE_VIEW_WINDOW_SIZE = "1280,1600"
BROWSER_START_TIMEOUT_SECONDS = 30  # snap/flatpak Chromium can take well over pydoll's 10 s default on a cold start
DEFAULT_SITE_TIMEOUT_SECONDS = 300

ENV_USER_AGENT = "BROKER_POKER_USER_AGENT"
ENV_HEADLESS = "BROKER_POKER_HEADLESS"  # "1": the child forces its scraper's browser headless
ENV_NO_HUMAN = "BROKER_POKER_NO_HUMAN"  # "1": a scraper that asks for a human is skipped instead
ENV_DEBUG_PORT = "BROKER_POKER_DEBUG_PORT"  # DevTools port the live view attaches to
ENV_DEMO_URL = "BROKER_POKER_DEMO_URL"  # developer-only live view demo page
ENV_SITE_TIMEOUT = "BROKER_POKER_SITE_TIMEOUT"  # seconds one scraper may run
