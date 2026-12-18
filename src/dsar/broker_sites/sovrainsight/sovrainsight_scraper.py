# sovrainsight.com — Opt-out and rights request form.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #opt-out-name                Full name
#   #opt-out-email               Email
#   #opt-out-phone               Phone number
#   #opt-out-details             Details
#   //input[@type="checkbox"]    Acknowledgement
#   //input[@type="radio"][@value="access"] RIGHT_TO_ACCESS choice
#   //input[@type="radio"][@value="deletion"] RIGHT_TO_DELETE choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://app.sovra.ai/opt-out'

FULL_NAME_FIELD = '//*[@id="opt-out-name"]'
EMAIL_FIELD = '//*[@id="opt-out-email"]'
PHONE_NUMBER_FIELD = '//*[@id="opt-out-phone"]'
DETAILS_FIELD = '//*[@id="opt-out-details"]'
ACKNOWLEDGEMENT_CHECKBOX = '//input[@type="checkbox"]'
RIGHT_TO_ACCESS_CHOICE = '//input[@type="radio"][@value="access"]'
RIGHT_TO_DELETE_CHOICE = '//input[@type="radio"][@value="deletion"]'
SUBMIT_BUTTON = '//form[.//*[@id="opt-out-name"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: RIGHT_TO_ACCESS_CHOICE,
    Right.RIGHT_TO_DELETE: RIGHT_TO_DELETE_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    message = SuperScraper.request_statement([right], broker='Sovra')
    await SuperScraper.check_boxes(tab, [entry])
    fields = {
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        DETAILS_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [ACKNOWLEDGEMENT_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Full name": FULL_NAME_FIELD,
            "Email": EMAIL_FIELD,
        })
    if not await tab.find(xpath=SUBMIT_BUTTON, raise_exc=False):
        print(f"{SuperScraper.OOPS} The submit button was not found.")

    if SuperScraper.DRY_RUN:
        await SuperScraper.screenshot(tab, f"dry_run_{right.value}")
        print(f"DRY RUN: would submit {right.name} for {SuperScraper.EMAIL}")
        return

    await SuperScraper.click_item_by_xpath(tab, SUBMIT_BUTTON, sleep=1)
    await asyncio.sleep(5)
    print(f"Submitted {right.name} for {SuperScraper.EMAIL} — confirm in the browser.")


async def main():
    SuperScraper()
    rights = SuperScraper.rights_to_exercise(RIGHT_MAP)
    if not rights:
        print("No requested privacy rights apply to this form — nothing to do.")
        return

    options = SuperScraper.build_chromium_options()
    async with Chrome(options=options) as browser:
        tab = await browser.start()
        for right in rights:
            entries = RIGHT_MAP[right]
            for entry in (entries if isinstance(entries, list) else [entries]):
                await submit_request(tab, right, entry)


asyncio.run(main())
