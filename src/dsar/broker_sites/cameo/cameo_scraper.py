# cameo.com — Opt-out of sharing and sale, on a Google Form.
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   //div[@role="listitem"][contains(., "Full name")]//input Full name
#   //div[@role="listitem"][contains(., "Email address")]//input Email
#   //div[@role="listitem"][contains(., "Phone number")]//input Phone number
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://docs.google.com/forms/u/0/d/e/1FAIpQLSfXFv7PWXMweYnKDXctaOXeaXt4PRFyaOKbSiN70YgLrGXBEw/viewform'

FULL_NAME_FIELD = '//div[@role="listitem"][contains(., "Full name")]//input'
EMAIL_FIELD = '//div[@role="listitem"][contains(., "Email address")]//input'
PHONE_NUMBER_FIELD = '//div[@role="listitem"][contains(., "Phone number")]//input'
SUBMIT_BUTTON = '//div[@role="button"][normalize-space()="Submit"]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: "this form",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    fields = {
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Full name": FULL_NAME_FIELD,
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
