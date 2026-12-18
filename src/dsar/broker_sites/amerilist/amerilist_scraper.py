# amerilist.com — Data privacy rights request form with a request-type dropdown.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_LIST_OF_THIRD_PARTIES, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   n=first_name                 First name
#   n=last_name                  Last name
#   n=emails                     Email
#   #phone-numbers               Phone number
#   n=street_address             Street address
#   n=street_address2            Address line 2
#   n=city                       City
#   n=region                     Region
#   n=zip_code                   ZIP code
#   #email_address_1             Second email
#   #request_type                Request type
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.amerilist.com/data-privacy-rights-request/'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@name="first_name"]'
LAST_NAME_FIELD = '//*[@name="last_name"]'
EMAIL_FIELD = '//*[@name="emails"]'
PHONE_NUMBER_FIELD = '//*[@id="phone-numbers"]'
STREET_ADDRESS_FIELD = '//*[@name="street_address"]'
ADDRESS_LINE_FIELD = '//*[@name="street_address2"]'
CITY_FIELD = '//*[@name="city"]'
REGION_FIELD = '//*[@name="region"]'
ZIP_CODE_FIELD = '//*[@name="zip_code"]'
SECOND_EMAIL_FIELD = '//*[@id="email_address_1"]'
REQUEST_TYPE_DROPDOWN = '//*[@id="request_type"]'
SUBMIT_BUTTON = '//form[.//*[@name="first_name"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Request to access their personal information",
    Right.RIGHT_TO_OPT_OUT: "Request to opt out of the sale of personal information",
    Right.RIGHT_TO_LIST_OF_THIRD_PARTIES: "Request to know what personal information we have about them",
    Right.RIGHT_TO_DELETE: "Request deletion of personal information",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Please Select": None,
    "Request to know what personal information we have about them": Right.RIGHT_TO_LIST_OF_THIRD_PARTIES,
    "Request to access their personal information": Right.RIGHT_TO_ACCESS,
    "Request deletion of personal information": Right.RIGHT_TO_DELETE,
    "Request to opt out of the sale of personal information": Right.RIGHT_TO_OPT_OUT,
    "Authorized Agent Request (where a third party is acting on behalf of the consumer)": None,
}
RIGHTS_OPTIONS_CSS = '#request_type option'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    await SuperScraper.fill_fields(tab, {REQUEST_TYPE_DROPDOWN: entry})
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        ADDRESS_LINE_FIELD: SuperScraper.ADDRESS_LINE_TWO,
        CITY_FIELD: SuperScraper.CITY,
        REGION_FIELD: SuperScraper.STATE,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        SECOND_EMAIL_FIELD: SuperScraper.EMAIL,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "Region": REGION_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
            "Second email": SECOND_EMAIL_FIELD,
        })
    if not await tab.find(xpath=SUBMIT_BUTTON, raise_exc=False):
        print(f"{SuperScraper.OOPS} The submit button was not found.")

    if SuperScraper.DRY_RUN:
        await SuperScraper.screenshot(tab, f"dry_run_{right.value}")
        print(f"DRY RUN: would submit {right.name} for {SuperScraper.EMAIL}")
        return

    input("Solve the CAPTCHA in the browser window, then press Enter to submit... ")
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
