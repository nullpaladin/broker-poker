# communityimpact.com — Data subject request form.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #dsr-name                    Full name
#   #dsr-email                   Email
#   #dsr-address                 Street address
#   #dsr-city                    City
#   #dsr-state                   State
#   #dsr-zipcode                 ZIP code
#   #dsr-details                 Additional details
#   #dsr-type                    Request type
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://communityimpact.com/dsr'

FULL_NAME_FIELD = '//*[@id="dsr-name"]'
EMAIL_FIELD = '//*[@id="dsr-email"]'
STREET_ADDRESS_FIELD = '//*[@id="dsr-address"]'
CITY_FIELD = '//*[@id="dsr-city"]'
STATE_FIELD = '//*[@id="dsr-state"]'
ZIP_CODE_FIELD = '//*[@id="dsr-zipcode"]'
ADDITIONAL_DETAILS_FIELD = '//*[@id="dsr-details"]'
REQUEST_TYPE_DROPDOWN = '//*[@id="dsr-type"]'
SUBMIT_BUTTON = '//form[.//*[@id="dsr-name"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Access My Data",
    Right.RIGHT_TO_OPT_OUT: ["Opt Out of Sale", "Opt Out of Targeted Advertising", "Opt Out of Profiling"],
    Right.RIGHT_TO_DELETE: "Delete My Data",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Access My Data": Right.RIGHT_TO_ACCESS,
    "Delete My Data": Right.RIGHT_TO_DELETE,
    "Correct My Data": None,
    "Opt Out of Sale": Right.RIGHT_TO_OPT_OUT,
    "Opt Out of Targeted Advertising": Right.RIGHT_TO_OPT_OUT,
    "Opt Out of Profiling": Right.RIGHT_TO_OPT_OUT,
}
RIGHTS_OPTIONS_CSS = '#dsr-type option'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    message = SuperScraper.request_statement([right], broker='Community Impact')
    await SuperScraper.fill_fields(tab, {REQUEST_TYPE_DROPDOWN: entry})
    fields = {
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
        EMAIL_FIELD: SuperScraper.EMAIL,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        ADDITIONAL_DETAILS_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Full name": FULL_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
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
