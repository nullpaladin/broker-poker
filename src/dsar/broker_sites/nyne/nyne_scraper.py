# nyne.ai — Privacy request form with a request-type dropdown.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# The optional text-message consent is left unselected.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #first_name                  First name
#   #last_name                   Last name
#   #email                       Email
#   #phone                       Phone number
#   #state                       State
#   #for_self                    Submitting for yourself
#   #request_type                Request type
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://nyne.ai/privacy-request-form/'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="first_name"]'
LAST_NAME_FIELD = '//*[@id="last_name"]'
EMAIL_FIELD = '//*[@id="email"]'
PHONE_NUMBER_FIELD = '//*[@id="phone"]'
STATE_FIELD = '//*[@id="state"]'
SUBMITTING_FOR_YOURSELF_FIELD = '//*[@id="for_self"]'
REQUEST_TYPE_DROPDOWN = '//*[@id="request_type"]'
SUBMIT_BUTTON = '//form[.//*[@id="first_name"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Access My Personal Information",
    Right.RIGHT_TO_OPT_OUT: ["Do Not Sell or Share My Personal Information", "Limit the Use of My Sensitive Personal Information"],
    Right.RIGHT_TO_DELETE: "Delete My Personal Information",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Select a request type": None,
    "Do Not Sell or Share My Personal Information": Right.RIGHT_TO_OPT_OUT,
    "Limit the Use of My Sensitive Personal Information": Right.RIGHT_TO_OPT_OUT,
    "Delete My Personal Information": Right.RIGHT_TO_DELETE,
    "Access My Personal Information": Right.RIGHT_TO_ACCESS,
    "Correct My Personal Information": None,
    "Other Privacy Request": None,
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
        STATE_FIELD: SuperScraper.STATE if SuperScraper.STATE in ['California', 'Colorado', 'Connecticut', 'Delaware', 'Florida', 'Iowa', 'Montana', 'Nebraska', 'New Hampshire', 'New Jersey', 'Oregon', 'Tennessee', 'Texas', 'Utah', 'Virginia'] else 'Other / Not listed',
        SUBMITTING_FOR_YOURSELF_FIELD: "Yes",
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "State": STATE_FIELD,
            "Submitting for yourself": SUBMITTING_FOR_YOURSELF_FIELD,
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
