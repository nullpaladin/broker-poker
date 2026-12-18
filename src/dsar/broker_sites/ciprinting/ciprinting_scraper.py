# ciprinting.com — Privacy request form (Community Impact printing).
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #name                        Full name
#   #email                       Email
#   #address                     Street address
#   #details                     Details
#   #request_type                Request type
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://ciprinting.com/privacy-request/'

FULL_NAME_FIELD = '//*[@id="name"]'
EMAIL_FIELD = '//*[@id="email"]'
STREET_ADDRESS_FIELD = '//*[@id="address"]'
DETAILS_FIELD = '//*[@id="details"]'
REQUEST_TYPE_DROPDOWN = '//*[@id="request_type"]'
SUBMIT_BUTTON = '//form[.//*[@id="name"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Confirm & Access My Data",
    Right.RIGHT_TO_OPT_OUT: "Opt Out of Data Sales/Sharing",
    Right.RIGHT_TO_DELETE: "Delete My Data",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Select your request...": None,
    "Confirm & Access My Data": Right.RIGHT_TO_ACCESS,
    "Correct My Data": None,
    "Delete My Data": Right.RIGHT_TO_DELETE,
    "Opt Out of Data Sales/Sharing": Right.RIGHT_TO_OPT_OUT,
    "Other Request": None,
}
RIGHTS_OPTIONS_CSS = '#request_type option'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    message = SuperScraper.request_statement([right], broker='CI Printing')
    await SuperScraper.fill_fields(tab, {REQUEST_TYPE_DROPDOWN: entry})
    fields = {
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
        EMAIL_FIELD: SuperScraper.EMAIL,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        DETAILS_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Full name": FULL_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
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
