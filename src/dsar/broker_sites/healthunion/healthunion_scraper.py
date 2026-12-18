# health-union.com — OneTrust form with dropdown questions and an image CAPTCHA.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_LIST_OF_THIRD_PARTIES, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #emailDSARElement            Email
#   #firstNameDSARElement        Full name
#   //*[@id="requestTypesDSARElement"] Request
#   //*[@id="formField55DSARElement"] Relationship
#   //*[(@role="option" or @role="radio") and normalize-space()= Requesting my own information
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://privacyportal.onetrust.com/webform/c402d2db-7536-4212-a23d-ed4a33c1b3b2/e3aec736-7c0a-4313-a3e7-132ff601397a'
CAPTCHA_TYPE = 'image'

EMAIL_FIELD = '//*[@id="emailDSARElement"]'
FULL_NAME_FIELD = '//*[@id="firstNameDSARElement"]'
REQUEST_DROPDOWN = '//*[@id="requestTypesDSARElement"]'
RELATIONSHIP_DROPDOWN = '//*[@id="formField55DSARElement"]'
REQUESTING_MY_OWN_INFORMATION_CHOICE = '//*[(@role="option" or @role="radio") and normalize-space()="Requesting my own Personal Information."]'
SUBMIT_BUTTON = '//*[@id="dsar-webform-submit-button"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: ["Access My Personal Information", "Obtain my information in a Portable Format"],
    Right.RIGHT_TO_OPT_OUT: "Opt-Out - Do Not Share or Sell My Personal Information (includes opting out of targeted advertising cookies)",
    Right.RIGHT_TO_LIST_OF_THIRD_PARTIES: "Obtain a list of the third parties to whom we have disclosed Personal Information.",
    Right.RIGHT_TO_DELETE: "Delete My Personal Information",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Requesting my own Personal Information.": None,
    "An authorized agent making a request on behalf of someone else.": None,
    "Access My Personal Information": Right.RIGHT_TO_ACCESS,
    "Correct My Personal Information": None,
    "Delete My Personal Information": Right.RIGHT_TO_DELETE,
    "Obtain my information in a Portable Format": Right.RIGHT_TO_ACCESS,
    "Obtain a list of the third parties to whom we have disclosed Personal Information.": Right.RIGHT_TO_LIST_OF_THIRD_PARTIES,
    "Appeal a previous decision on a request.": None,
    "Opt-Out - Do Not Share or Sell My Personal Information (includes opting out of targeted advertising cookies)": Right.RIGHT_TO_OPT_OUT,
}
RIGHTS_OPTIONS_CSS = '[role="option"]'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(9)

    await SuperScraper.click_item_by_xpath(tab, REQUESTING_MY_OWN_INFORMATION_CHOICE, sleep=1)
    option_label = "Community Member or Website Visitor (Consumer)"
    await SuperScraper.choose_dropdown_option_by_xpath(tab, RELATIONSHIP_DROPDOWN, f'//*[@role="option"][normalize-space()="{option_label}"]', sleep=1)
    await SuperScraper.click_item_by_xpath(tab, REQUEST_DROPDOWN, sleep=1)
    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)
    await SuperScraper.click_item_by_xpath(tab, f'//*[@role="option"][normalize-space()="{entry}"]', sleep=1)
    fields = {
        EMAIL_FIELD: SuperScraper.EMAIL,
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Email": EMAIL_FIELD,
            "Full name": FULL_NAME_FIELD,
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
