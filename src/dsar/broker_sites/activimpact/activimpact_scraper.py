# activimpact.ai — OneTrust form framed on activimpact.ai/dsar.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_LIST_OF_THIRD_PARTIES, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #firstNameDSARElement        First name
#   #lastNameDSARElement         Last name
#   #emailDSARElement            Email
#   #countryDSARElement          Country
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar import js_utils
from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://rorpartners-privacy.my.onetrust.com/webform/d0cdf2ee-71d9-477a-be86-8a96dceab8ca/863182c1-7a6b-489f-87bd-ef0182b710f4'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="firstNameDSARElement"]'
LAST_NAME_FIELD = '//*[@id="lastNameDSARElement"]'
EMAIL_FIELD = '//*[@id="emailDSARElement"]'
COUNTRY_FIELD = '//*[@id="countryDSARElement"]'
SUBMIT_BUTTON = '//*[@id="dsar-webform-submit-button"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Please provide me with access to my personal information",
    Right.RIGHT_TO_OPT_OUT: ["Please do not sell my personal information", "Please do not use my personal information for targeted ads", "Request to limit the use and disclosure of sensitive personal information"],
    Right.RIGHT_TO_LIST_OF_THIRD_PARTIES: "Request to know what information was sold or shared, and to/with which categories of third parties",
    Right.RIGHT_TO_DELETE: "Please delete my personal information",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Prospective Employee": None,
    "Customer/Consumer": None,
    "Employee": None,
    "Please do not sell my personal information": Right.RIGHT_TO_OPT_OUT,
    "Please provide me with access to my personal information": Right.RIGHT_TO_ACCESS,
    "Please correct my personal information": None,
    "Please delete my personal information": Right.RIGHT_TO_DELETE,
    "Please do not use my personal information for targeted ads": Right.RIGHT_TO_OPT_OUT,
    "Request to know what information was sold or shared, and to/with which categories of third parties": Right.RIGHT_TO_LIST_OF_THIRD_PARTIES,
    "Request to limit the use and disclosure of sensitive personal information": Right.RIGHT_TO_OPT_OUT,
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

    await _choose_option(tab, "Customer/Consumer")
    await _choose_option(tab, entry)
    field = await tab.find(xpath=COUNTRY_FIELD, raise_exc=False)
    if not field or not await js_utils.fill_autocomplete(tab, field, "United States"):
        print(f"{SuperScraper.OOPS} The value for {COUNTRY_FIELD} was not selected.")
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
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
