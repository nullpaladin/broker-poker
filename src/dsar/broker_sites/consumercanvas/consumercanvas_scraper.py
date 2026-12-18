# consumercanvas.net — OneTrust privacy rights portal; one request type per submission.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #firstNameDSARElement        First name
#   #lastNameDSARElement         Last name
#   #emailDSARElement            Email
#   #requestDetailsDSARElement   Request details
#   #countryDSARElement          Country
#   #stateDSARElement            State
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar import js_utils
from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://privacyportal-eu.onetrust.com/webform/07a2e8c2-346a-4f58-865f-0d56c9baaff5/e6013ecc-3719-4f58-adb1-5121ea4797f8'
CAPTCHA_TYPE = 'image'

FIRST_NAME_FIELD = '//*[@id="firstNameDSARElement"]'
LAST_NAME_FIELD = '//*[@id="lastNameDSARElement"]'
EMAIL_FIELD = '//*[@id="emailDSARElement"]'
REQUEST_DETAILS_FIELD = '//*[@id="requestDetailsDSARElement"]'
COUNTRY_FIELD = '//*[@id="countryDSARElement"]'
STATE_FIELD = '//*[@id="stateDSARElement"]'
SUBMIT_BUTTON = '//*[@id="dsar-webform-submit-button"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Request to Know/Access My Personal Information",
    Right.RIGHT_TO_OPT_OUT: ["Opt Out of Sales, Sharing, or Targeted Advertising of My Personal Information", "Limit the Use and Disclosure of My Sensitive Personal Information"],
    Right.RIGHT_TO_DELETE: "Request to Delete My Personal Information",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "U.S. Consumer": None,
    "U.S. Former Employee or Applicant": None,
    "Agent on Behalf of Another U.S. Resident": None,
    "Opt Out of Sales, Sharing, or Targeted Advertising of My Personal Information": Right.RIGHT_TO_OPT_OUT,
    "Limit the Use and Disclosure of My Sensitive Personal Information": Right.RIGHT_TO_OPT_OUT,
    "Request to Know/Access My Personal Information": Right.RIGHT_TO_ACCESS,
    "Request to Delete My Personal Information": Right.RIGHT_TO_DELETE,
    "Request to Correct My Inaccurate Personal Information": None,
    "Appeal a Prior Privacy Decision": None,
    "Request to Know/Access My Consumer Health Data": None,
    "Request to Delete My Consumer Health Data": None,
    "Opt Out of Processing My Consumer Health Data": None,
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

    message = SuperScraper.request_statement([right], broker='Consumer Canvas')
    await _choose_option(tab, "U.S. Consumer")
    await _choose_option(tab, entry)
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
        REQUEST_DETAILS_FIELD: message,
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
