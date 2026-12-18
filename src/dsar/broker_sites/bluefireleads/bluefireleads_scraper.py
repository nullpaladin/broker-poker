# bluefireleads.com — Data rights portal with a reason dropdown.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #first-name-input            First name
#   #last-name-input             Last name
#   #address-input               Street address
#   #city-input                  City
#   #state-input                 State
#   #zip-code-input              ZIP code
#   #phone-input                 Phone number
#   #email-input                 Email
#   #legal-checkbox-input        Legal declaration
#   #request-reason-input        Reason
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://datarights.bluefireleads.com/'

FIRST_NAME_FIELD = '//*[@id="first-name-input"]'
LAST_NAME_FIELD = '//*[@id="last-name-input"]'
STREET_ADDRESS_FIELD = '//*[@id="address-input"]'
CITY_FIELD = '//*[@id="city-input"]'
STATE_FIELD = '//*[@id="state-input"]'
ZIP_CODE_FIELD = '//*[@id="zip-code-input"]'
PHONE_NUMBER_FIELD = '//*[@id="phone-input"]'
EMAIL_FIELD = '//*[@id="email-input"]'
LEGAL_DECLARATION_CHECKBOX = '//*[@id="legal-checkbox-input"]'
REASON_DROPDOWN = '//*[@id="request-reason-input"]'
SUBMIT_BUTTON = '//button[contains(@class, "submit-button")]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Right to Know",
    Right.RIGHT_TO_OPT_OUT: ["Opt-Out of Sale and Use", "Opt-Out of Use of Sensitive Personal Information"],
    Right.RIGHT_TO_DELETE: "Right to Delete",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Select Reason": None,
    "Opt-Out of Sale and Use": Right.RIGHT_TO_OPT_OUT,
    "Opt-Out of Use of Sensitive Personal Information": Right.RIGHT_TO_OPT_OUT,
    "Right to Delete": Right.RIGHT_TO_DELETE,
    "Right to Know": Right.RIGHT_TO_ACCESS,
    "Right to Correct": None,
}
RIGHTS_OPTIONS_CSS = '#request-reason-input option'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    await SuperScraper.fill_fields(tab, {REASON_DROPDOWN: entry})
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE_ABBREVIATED,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        EMAIL_FIELD: SuperScraper.EMAIL,
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [LEGAL_DECLARATION_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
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
