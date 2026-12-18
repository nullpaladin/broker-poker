# big-village.com — OneTrust web form.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #firstNameDSARElement        First name
#   #lastNameDSARElement         Last name
#   #emailDSARElement            Email
#   #loyaltyIdDSARElement        Phone number
#   #vendorIdDSARElement         Mobile advertising ID
#   #requestDetailsDSARElement   Additional details
#   #countryDSARElement          Country
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar import js_utils
from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://privacyportal.onetrust.com/webform/c932354f-213d-43fb-8919-af488348bf01/22b7780c-19e7-4fa6-913a-ecac20c097f0'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="firstNameDSARElement"]'
LAST_NAME_FIELD = '//*[@id="lastNameDSARElement"]'
EMAIL_FIELD = '//*[@id="emailDSARElement"]'
PHONE_NUMBER_FIELD = '//*[@id="loyaltyIdDSARElement"]'
MOBILE_ADVERTISING_ID_FIELD = '//*[@id="vendorIdDSARElement"]'
ADDITIONAL_DETAILS_FIELD = '//*[@id="requestDetailsDSARElement"]'
COUNTRY_FIELD = '//*[@id="countryDSARElement"]'
SUBMIT_BUTTON = '//*[@id="dsar-webform-submit-button"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: ["Info request", "Data portability"],
    Right.RIGHT_TO_OPT_OUT: ["Do not sell my information", "Opt out"],
    Right.RIGHT_TO_DELETE: "Data deletion",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Opt out": Right.RIGHT_TO_OPT_OUT,
    "Update data": None,
    "Info request": Right.RIGHT_TO_ACCESS,
    "Data deletion": Right.RIGHT_TO_DELETE,
    "Object to processing": None,
    "Data portability": Right.RIGHT_TO_ACCESS,
    "Restrict processing": None,
    "Do not sell my information": Right.RIGHT_TO_OPT_OUT,
    "General request": None,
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

    message = SuperScraper.request_statement([right], broker='Big Village')
    await _choose_option(tab, entry)
    field = await tab.find(xpath=COUNTRY_FIELD, raise_exc=False)
    if not field or not await js_utils.fill_autocomplete(tab, field, "United States"):
        print(f"{SuperScraper.OOPS} The value for {COUNTRY_FIELD} was not selected.")
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        MOBILE_ADVERTISING_ID_FIELD: SuperScraper.ADVERTISING_ID,
        ADDITIONAL_DETAILS_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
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
