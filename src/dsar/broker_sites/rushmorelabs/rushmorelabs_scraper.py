# rushmorelabs.com — OneTrust privacy rights request portal.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Access uses "Know categories": the "specific pieces" choice also demands a signed declaration upload, which is left to the person.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #firstNameDSARElement        First name
#   #lastNameDSARElement         Last name
#   #emailDSARElement            Email
#   #formField34DSARElement      Street address
#   #formField36DSARElement      City
#   #phoneNumberDSARElement      Phone number
#   #zipDSARElement              ZIP code
#   #requestDetailsDSARElement   Request details
#   #formField40DSARElement      U.S. State
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar import js_utils
from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://privacyportal.onetrust.com/webform/94afa614-d9cb-419b-99f1-20c87afaca7f/15a2d192-b093-4c31-9c0d-359cf4394128'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="firstNameDSARElement"]'
LAST_NAME_FIELD = '//*[@id="lastNameDSARElement"]'
EMAIL_FIELD = '//*[@id="emailDSARElement"]'
STREET_ADDRESS_FIELD = '//*[@id="formField34DSARElement"]'
CITY_FIELD = '//*[@id="formField36DSARElement"]'
PHONE_NUMBER_FIELD = '//*[@id="phoneNumberDSARElement"]'
ZIP_CODE_FIELD = '//*[@id="zipDSARElement"]'
REQUEST_DETAILS_FIELD = '//*[@id="requestDetailsDSARElement"]'
U_S_STATE_FIELD = '//*[@id="formField40DSARElement"]'
SUBMIT_BUTTON = '//*[@id="dsar-webform-submit-button"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Know categories of personal data",
    Right.RIGHT_TO_OPT_OUT: ["Opt-out of sale or sharing of personal information", "Limit Use / Disclosure of Sensitive Personal Information"],
    Right.RIGHT_TO_DELETE: "Erase personal data",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Consumer": None,
    "Authorized Agent": None,
    "Power of Attorney": None,
    "Know categories of personal data": Right.RIGHT_TO_ACCESS,
    "Know specific pieces of personal data": None,
    "Update/correct personal data": None,
    "Erase personal data": Right.RIGHT_TO_DELETE,
    "Object/restrict processing of personal data": None,
    "File a complaint regarding personal data": None,
    "Object to automated individual decision making": None,
    "Obtain personal data to transmit to a third-party": None,
    "Raise concerns or ask questions about personal data": None,
    "Opt-out of sale or sharing of personal information": Right.RIGHT_TO_OPT_OUT,
    "Limit Use / Disclosure of Sensitive Personal Information": Right.RIGHT_TO_OPT_OUT,
    "Appeal previously denied request": None,
}
RIGHTS_OPTIONS_CSS = '[role="option"], [role="radio"], [role="checkbox"]'


async def _choose_option(tab, label):
    """Press one of the form's button-style choices."""
    option = await tab.find(
        xpath=f'//*[@role="option" or @role="radio" or @role="checkbox"][normalize-space()="{label}"]', raise_exc=False
    )
    if not option:
        print(f"{SuperScraper.OOPS} The choice {label!r} was not found.")
        return
    await option.click()
    await asyncio.sleep(1)


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(9)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    message = SuperScraper.request_statement([right], broker='Rushmore Labs')
    await _choose_option(tab, "Consumer")
    await _choose_option(tab, entry)
    field = await tab.find(xpath=U_S_STATE_FIELD, raise_exc=False)
    if not field or not await js_utils.fill_autocomplete(tab, field, SuperScraper.STATE):
        print(f"{SuperScraper.OOPS} The value for {U_S_STATE_FIELD} was not selected.")
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        REQUEST_DETAILS_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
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
