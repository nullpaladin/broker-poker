# coxautoinc.com — OneTrust form framed on coxautoinc.com/consumerprivacyrights.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #firstNameDSARElement        First name
#   #lastNameDSARElement         Last name
#   #emailDSARElement            Email
#   #phoneNumberDSARElement      Phone number
#   #addressDSARElement          Street address
#   #cityDSARElement             City
#   #zipDSARElement              ZIP code
#   #stateDSARElement            State
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar import js_utils
from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://privacyportal.onetrust.com/webform/f8f92a39-69a1-4fd9-b11e-c1a105cfb5ae/090f97f4-8f8d-4ec8-896a-5f56d4832244?px=&oneTrustWebform=CAI&abc='
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="firstNameDSARElement"]'
LAST_NAME_FIELD = '//*[@id="lastNameDSARElement"]'
EMAIL_FIELD = '//*[@id="emailDSARElement"]'
PHONE_NUMBER_FIELD = '//*[@id="phoneNumberDSARElement"]'
STREET_ADDRESS_FIELD = '//*[@id="addressDSARElement"]'
CITY_FIELD = '//*[@id="cityDSARElement"]'
ZIP_CODE_FIELD = '//*[@id="zipDSARElement"]'
STATE_FIELD = '//*[@id="stateDSARElement"]'
SUBMIT_BUTTON = '//*[@id="dsar-webform-submit-button"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Right to Know/Access",
    Right.RIGHT_TO_OPT_OUT: ["Right to Opt-Out of Data Sale", "Right to Opt-Out of Targeted Advertising"],
    Right.RIGHT_TO_DELETE: "Right to Delete",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Consumer": None,
    "Authorized Agent": None,
    "Right to Know/Access": Right.RIGHT_TO_ACCESS,
    "Right to Delete": Right.RIGHT_TO_DELETE,
    "Right to Correct Inaccuracies": None,
    "Right to Opt-Out of Data Sale": Right.RIGHT_TO_OPT_OUT,
    "Right to Opt-Out of Targeted Advertising": Right.RIGHT_TO_OPT_OUT,
    "Delete and Withdraw Consent to Process My Sensitive Data": None,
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
    # The request types only appear once this is chosen.
    field = await tab.find(xpath=STATE_FIELD, raise_exc=False)
    if not field or not await js_utils.fill_autocomplete(tab, field, SuperScraper.STATE):
        print(f"{SuperScraper.OOPS} The value for {STATE_FIELD} was not selected.")
    await asyncio.sleep(2)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    await _choose_option(tab, "Consumer")
    await _choose_option(tab, entry)
    await _choose_option(tab, "I understand and confirm")
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
    }
    # The form drops these fields for some request types.
    if right in (Right.RIGHT_TO_OPT_OUT,):
        for xpath in (STREET_ADDRESS_FIELD, CITY_FIELD, ZIP_CODE_FIELD):
            del fields[xpath]
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        required = {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
        }
        await SuperScraper.assert_fields_filled(
            tab, {label: xpath for label, xpath in required.items() if xpath in fields}
        )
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
