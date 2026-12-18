# foursquare.com — Opt-out of sale/sharing keyed on a mobile advertising ID.
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# Access and deletion are not on this form.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   n=id                         Advertising ID
#   //input[@name="dontSellOrShareMyInfo"] RIGHT_TO_OPT_OUT choice
#   //input[@name="limitUseOfSensitiveInfo"] RIGHT_TO_OPT_OUT choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://foursquare.com/data-requests'

ADVERTISING_ID_FIELD = '//*[@name="id"]'
RIGHT_TO_OPT_OUT_CHOICE = '//input[@name="dontSellOrShareMyInfo"]'
RIGHT_TO_OPT_OUT_CHOICE_AGAIN = '//input[@name="limitUseOfSensitiveInfo"]'
SUBMIT_BUTTON = '//input[@name="id"]/ancestor::form//input[@type="submit"]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: [RIGHT_TO_OPT_OUT_CHOICE, RIGHT_TO_OPT_OUT_CHOICE_AGAIN],
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    fields = {
        ADVERTISING_ID_FIELD: SuperScraper.ADVERTISING_ID,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, choices)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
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
    if not SuperScraper.ADVERTISING_ID:
        print("This form needs a mobile advertising ID (ADVERTISING_IDS) — nothing to do.")
        return

    options = SuperScraper.build_chromium_options()
    async with Chrome(options=options) as browser:
        tab = await browser.start()
        await submit_request(tab, rights)


asyncio.run(main())
