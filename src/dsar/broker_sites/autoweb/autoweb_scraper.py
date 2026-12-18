# autoweb.com — OneTrust data subject request form.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_LIST_OF_THIRD_PARTIES, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #firstNameDSARElement        First name
#   #lastNameDSARElement         Last name
#   #emailDSARElement            Email
#   #phoneNumberDSARElement      Phone number
#   #countryDSARElement          Country
#   #stateDSARElement            State
#   #formField80DSARElement      Request to Know period
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar import js_utils
from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://privacyportal.onetrust.com/webform/27aa5d67-8136-4a08-ae4b-9860992e2375/f84362ef-6901-4a8c-9a52-e7b06dbb4e6b'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="firstNameDSARElement"]'
LAST_NAME_FIELD = '//*[@id="lastNameDSARElement"]'
EMAIL_FIELD = '//*[@id="emailDSARElement"]'
PHONE_NUMBER_FIELD = '//*[@id="phoneNumberDSARElement"]'
COUNTRY_FIELD = '//*[@id="countryDSARElement"]'
STATE_FIELD = '//*[@id="stateDSARElement"]'
REQUEST_TO_KNOW_PERIOD_FIELD = '//*[@id="formField80DSARElement"]'
SUBMIT_BUTTON = '//*[@id="dsar-webform-submit-button"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Request to Know - Specific Pieces of Personal Information",
    Right.RIGHT_TO_OPT_OUT: ["Request to Opt-Out (Do Not Sell or Share My Personal Information", "Request to Limit Use & Disclosure of Sensitive Personal Information"],
    Right.RIGHT_TO_LIST_OF_THIRD_PARTIES: "Request to Know - Categories of Personal Information & Sources",
    Right.RIGHT_TO_DELETE: "Request to Delete Personal Information",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Consumer": None,
    "Consumer - Household": None,
    "Consumer - B2B": None,
    "Employee/Job Applicant": None,
    "Minor or Parent/Guardian": None,
    "Authorized Agent": None,
    "Vendor": None,
    "Prospective Customer": None,
    "Other": None,
    "Request to Opt-In": None,
    "Request to Delete Personal Information": Right.RIGHT_TO_DELETE,
    "Request to Know - Specific Pieces of Personal Information": Right.RIGHT_TO_ACCESS,
    "Request to Know - Categories of Personal Information & Sources": Right.RIGHT_TO_LIST_OF_THIRD_PARTIES,
    "Request to Correct Inaccurate Personal Information": None,
    "Request to Opt-Out (Do Not Sell or Share My Personal Information": Right.RIGHT_TO_OPT_OUT,
    "Request to Limit Use & Disclosure of Sensitive Personal Information": Right.RIGHT_TO_OPT_OUT,
    "Appeal a Denied Request": None,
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

    await _choose_option(tab, "Consumer")
    await _choose_option(tab, entry)
    if right in (Right.RIGHT_TO_ACCESS,):
        field = await tab.find(xpath=REQUEST_TO_KNOW_PERIOD_FIELD, raise_exc=False)
        if not field or not await js_utils.fill_autocomplete(tab, field, "All personal information maintained about me, including information collected before the previous 12 months"):
            print(f"{SuperScraper.OOPS} The value for {REQUEST_TO_KNOW_PERIOD_FIELD} was not selected.")
    field = await tab.find(xpath=COUNTRY_FIELD, raise_exc=False)
    if not field or not await js_utils.fill_autocomplete(tab, field, "United States"):
        print(f"{SuperScraper.OOPS} The value for {COUNTRY_FIELD} was not selected.")
    field = await tab.find(xpath=STATE_FIELD, raise_exc=False)
    if not field or not await js_utils.fill_autocomplete(tab, field, SuperScraper.STATE):
        print(f"{SuperScraper.OOPS} The value for {STATE_FIELD} was not selected.")
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
    }
    # The form drops these fields for some request types.
    if right in (Right.RIGHT_TO_OPT_OUT, Right.RIGHT_TO_LIST_OF_THIRD_PARTIES,):
        for xpath in (FIRST_NAME_FIELD, LAST_NAME_FIELD):
            del fields[xpath]
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        required = {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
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
