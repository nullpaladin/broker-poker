# becausal.com — Data subject request form with one checkbox per right.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #Full-Name                   Full name
#   #Email-Address               Email
#   #Select-your-state           State
#   #Phone-Number                Phone number
#   #No                          Not an authorized agent
#   #Consent-Privacy             Declaration
#   #request_access              Access (Know) My Personal Information
#   #request_delete              Delete My Personal Information
#   #request_limit_sensitive     Limit the Use of My Sensitive Personal Information (Precise 
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.becausal.com/data-subject-requests'

FULL_NAME_FIELD = '//*[@id="Full-Name"]'
EMAIL_FIELD = '//*[@id="Email-Address"]'
STATE_FIELD = '//*[@id="Select-your-state"]'
PHONE_NUMBER_FIELD = '//*[@id="Phone-Number"]'
NOT_AN_AUTHORIZED_AGENT_CHECKBOX = '//*[@id="No"]'
DECLARATION_CHECKBOX = '//*[@id="Consent-Privacy"]'
ACCESS_KNOW_MY_PERSONAL_INFORMATION_CHOI = '//*[@id="request_access"]'
DELETE_MY_PERSONAL_INFORMATION_CHOICE = '//*[@id="request_delete"]'
LIMIT_THE_USE_OF_MY_SENSITIVE_PERSONAL_I = '//*[@id="request_limit_sensitive"]'
SUBMIT_BUTTON = '//form[.//*[@id="Full-Name"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: ACCESS_KNOW_MY_PERSONAL_INFORMATION_CHOI,
    Right.RIGHT_TO_OPT_OUT: LIMIT_THE_USE_OF_MY_SENSITIVE_PERSONAL_I,
    Right.RIGHT_TO_DELETE: DELETE_MY_PERSONAL_INFORMATION_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Access (Know) My Personal Information": Right.RIGHT_TO_ACCESS,
    "Delete My Personal Information": Right.RIGHT_TO_DELETE,
    "Limit the Use of My Sensitive Personal Information (Precise Location)": Right.RIGHT_TO_OPT_OUT,
    "Correct My Personal Information": None,
    "Other": None,
}
RIGHTS_OPTIONS_CSS = 'label[for="request_access"], label:has(> #request_access), label[for="request_delete"], label:has(> #request_delete), label[for="request_limit_sensitive"], label:has(> #request_limit_sensitive), label[for="request_correct"], label:has(> #request_correct), label[for="request_other"], label:has(> #request_other)'


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    fields = {
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
        EMAIL_FIELD: SuperScraper.EMAIL,
        STATE_FIELD: SuperScraper.STATE,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, [*choices, NOT_AN_AUTHORIZED_AGENT_CHECKBOX, DECLARATION_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Full name": FULL_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "State": STATE_FIELD,
        })
    if not await tab.find(xpath=SUBMIT_BUTTON, raise_exc=False):
        print(f"{SuperScraper.OOPS} The submit button was not found.")

    if SuperScraper.DRY_RUN:
        await SuperScraper.screenshot(tab, "dry_run")
        print(f"DRY RUN: would submit {', '.join(right.name for right in rights)} for {SuperScraper.EMAIL}")
        return

    await SuperScraper.click_item_by_xpath(tab, SUBMIT_BUTTON, sleep=1)
    await asyncio.sleep(5)
    print(f"Submitted {', '.join(right.name for right in rights)} for {SuperScraper.EMAIL} — confirm in the browser.")


async def main():
    SuperScraper()
    rights = SuperScraper.rights_to_exercise(RIGHT_MAP)
    if not rights:
        print("No requested privacy rights apply to this form — nothing to do.")
        return

    options = SuperScraper.build_chromium_options()
    async with Chrome(options=options) as browser:
        tab = await browser.start()
        await submit_request(tab, rights)


asyncio.run(main())
