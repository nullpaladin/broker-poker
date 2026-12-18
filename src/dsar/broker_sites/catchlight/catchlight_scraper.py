# catchlight.ai — OneTrust form that accepts Texas residents only.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_LIST_OF_THIRD_PARTIES, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #firstNameDSARElement        First name
#   #lastNameDSARElement         Last name
#   #addressDSARElement          Street address
#   #cityDSARElement             City
#   #zipDSARElement              ZIP code
#   #emailDSARElement            Email
#   #formField91DSARElement      Phone number
#   //*[(@role="option" or @role="radio") and normalize-space()= No authorized agent
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://privacyportal.onetrust.com/webform/0eed0401-3fa0-4eac-af40-ebc20bde018d/af289f8b-8d6e-44c1-ae80-89224100613d'

FIRST_NAME_FIELD = '//*[@id="firstNameDSARElement"]'
LAST_NAME_FIELD = '//*[@id="lastNameDSARElement"]'
STREET_ADDRESS_FIELD = '//*[@id="addressDSARElement"]'
CITY_FIELD = '//*[@id="cityDSARElement"]'
ZIP_CODE_FIELD = '//*[@id="zipDSARElement"]'
EMAIL_FIELD = '//*[@id="emailDSARElement"]'
PHONE_NUMBER_FIELD = '//*[@id="formField91DSARElement"]'
NO_AUTHORIZED_AGENT_CHOICE = '//*[(@role="option" or @role="radio") and normalize-space()="No"]'
SUBMIT_BUTTON = '//*[@id="dsar-webform-submit-button"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Request to Access - Specific Pieces of Personal Information",
    Right.RIGHT_TO_OPT_OUT: "Do Not Sell or Share My Personal Information/Opt-Out",
    Right.RIGHT_TO_LIST_OF_THIRD_PARTIES: "Request to Know - Categories of Personal Information & Sources",
    Right.RIGHT_TO_DELETE: "Request to Delete Personal Information",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Consumer": None,
    "Business Relationship with Catchlight": None,
    "Prospective Business Relationship with Catchlight": None,
    "Do Not Sell or Share My Personal Information/Opt-Out": Right.RIGHT_TO_OPT_OUT,
    "Request to Delete Personal Information": Right.RIGHT_TO_DELETE,
    "Request to Know - Categories of Personal Information & Sources": Right.RIGHT_TO_LIST_OF_THIRD_PARTIES,
    "Request to Access - Specific Pieces of Personal Information": Right.RIGHT_TO_ACCESS,
    "Request to Correct Personal Information (A Catchlight associate will contact you)": None,
    "Yes": None,
    "No": None,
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

    await SuperScraper.click_item_by_xpath(tab, NO_AUTHORIZED_AGENT_CHOICE, sleep=1)
    await _choose_option(tab, "Consumer")
    await _choose_option(tab, entry)
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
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
    if SuperScraper.STATE_ABBREVIATED != 'TX':
        print("This form only accepts requests from TX residents — nothing to do.")
        return

    options = SuperScraper.build_chromium_options()
    async with Chrome(options=options) as browser:
        tab = await browser.start()
        for right in rights:
            entries = RIGHT_MAP[right]
            for entry in (entries if isinstance(entries, list) else [entries]):
                await submit_request(tab, right, entry)


asyncio.run(main())
