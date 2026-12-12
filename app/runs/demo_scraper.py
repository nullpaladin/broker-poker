"""Developer-only demo, not a broker scraper: opens the app's own local demo page (BP_DEMO_URL) so the live
CAPTCHA view can be tried without touching, or submitting to, any broker site."""
import asyncio
import os

from pydoll.browser.chromium import Chrome
from pydoll.browser.options import ChromiumOptions


async def main():
    options = ChromiumOptions()
    options.binary_location = os.environ["CHROMIUM_LOCATION"]
    options.add_argument("--no-sandbox")
    async with Chrome(options=options) as browser:
        tab = await browser.start()
        await tab.go_to(os.environ["BP_DEMO_URL"])
        await asyncio.sleep(1)
        print("Demo form ready. Type the code from the image, click Submit, then press Enter...")
        input()
        print("Demo finished.")

asyncio.run(main())
