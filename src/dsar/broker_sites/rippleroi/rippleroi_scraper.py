# ripple-roi.com — Squarespace personal rights request form.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_LIST_OF_THIRD_PARTIES, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   //input[contains(@id, "-fname-field")] First name
#   //input[contains(@id, "-lname-field")] Last name
#   //input[@type="email"]       Email
#   #text-81cc650a-9d64-4dd1-9ee0-aec5d5db7837-field State of residency
#   //input[@name="checkbox-2ce4d154-d11c-415b-a2c6-da93d2cd2652 My own behalf
#   //input[contains(@value, "penalty of perjury")] Perjury declaration
#   #select-b51b2181-7ebe-4b76-9913-8ebc1a623cc4-field Type of request
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.ripple-roi.com/personal-rights-and-request-form'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//input[contains(@id, "-fname-field")]'
LAST_NAME_FIELD = '//input[contains(@id, "-lname-field")]'
EMAIL_FIELD = '//input[@type="email"]'
STATE_OF_RESIDENCY_FIELD = '//*[@id="text-81cc650a-9d64-4dd1-9ee0-aec5d5db7837-field"]'
MY_OWN_BEHALF_CHECKBOX = '//input[@name="checkbox-2ce4d154-d11c-415b-a2c6-da93d2cd2652-field"][@value="My Own Behalf"]'
PERJURY_DECLARATION_CHECKBOX = '//input[contains(@value, "penalty of perjury")]'
TYPE_OF_REQUEST_DROPDOWN = '//*[@id="select-b51b2181-7ebe-4b76-9913-8ebc1a623cc4-field"]'
SUBMIT_BUTTON = '//form[.//input[contains(@id, "-fname-field")]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Access to personal information you have about me",
    Right.RIGHT_TO_LIST_OF_THIRD_PARTIES: "Identification of the third parties or categories of third parties to whom you have disclosed my personal information",
    Right.RIGHT_TO_DELETE: "Removal of personal information",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Select an option": None,
    "Removal of personal information": Right.RIGHT_TO_DELETE,
    "Correction of personal information": None,
    "Access to personal information you have about me": Right.RIGHT_TO_ACCESS,
    "Information about how Ripple On Impact uses your personal information": None,
    "Identification of the categories of personal information you have about me or that you have disclosed to third parties": None,
    "Identification of the third parties or categories of third parties to whom you have disclosed my personal information": Right.RIGHT_TO_LIST_OF_THIRD_PARTIES,
}
RIGHTS_OPTIONS_CSS = '#select-b51b2181-7ebe-4b76-9913-8ebc1a623cc4-field option'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    await SuperScraper.fill_fields(tab, {TYPE_OF_REQUEST_DROPDOWN: entry})
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        STATE_OF_RESIDENCY_FIELD: SuperScraper.STATE,
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [MY_OWN_BEHALF_CHECKBOX, PERJURY_DECLARATION_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "State of residency": STATE_OF_RESIDENCY_FIELD,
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
