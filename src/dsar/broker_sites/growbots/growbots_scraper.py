# growbots.com — Email opt-out on a Google Form framed on growbots.com.
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# Other requests are made through the site's privacy policy contact.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   //div[@role="listitem"][contains(., "Email")]//input Email
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://docs.google.com/forms/d/e/1FAIpQLSfsJqs7OCQRQv3b1BkcJ5Sc2w0TO7s7D5rxSo_WMPFLQVLjsQ/viewform?embedded=true'

EMAIL_FIELD = '//div[@role="listitem"][contains(., "Email")]//input'
SUBMIT_BUTTON = '//div[@role="button"][normalize-space()="Submit"]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: "this form",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    fields = {
        EMAIL_FIELD: SuperScraper.EMAIL,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Email": EMAIL_FIELD,
        })
    if not await tab.find(xpath=SUBMIT_BUTTON, raise_exc=False):
        print(f"{SuperScraper.OOPS} The submit button was not found.")

    if SuperScraper.DRY_RUN:
        await SuperScraper.screenshot(tab, "dry_run")
        print(f"DRY RUN: would submit {', '.join(right.name for right in rights)} for {SuperScraper.EMAIL}")
        return

    await SuperScraper.click_item_by_xpath(tab, SUBMIT_BUTTON, sleep=1)
    await asyncio.sleep(5)
    print(f"Submitted {', '.join(right.name for right in rights)} for {SuperScraper.EMAIL} — confirm in the browser.")


async def main():
    SuperScraper()
    rights = SuperScraper.rights_to_exercise(RIGHT_MAP)
    if not rights:
        print("No requested privacy rights apply to this form — nothing to do.")
        return

    options = SuperScraper.build_chromium_options()
    async with Chrome(options=options) as browser:
        tab = await browser.start()
        await submit_request(tab, rights)


asyncio.run(main())
