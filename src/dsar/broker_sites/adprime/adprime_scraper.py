# adprime.com — U.S. privacy rights request page.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #select-58910863-afca-44ef-b7b7-7ef8b6a604a8-field State of residence
#   #name-9dafc9b4-bc23-4a03-95dc-c3d2ba7f8088-fname-field First name
#   #name-9dafc9b4-bc23-4a03-95dc-c3d2ba7f8088-lname-field Last name
#   #email-76cfcaf9-db15-4cc5-adea-6ba5a2be94de-field Email
#   #textarea-7c9f6253-efb5-433c-8cc6-931c471baac0-field Comments
#   //input[@type="checkbox"][@value="Other"] Relationship: Other
#   //input[starts-with(@name, "checkbox-6580605b")] Perjury declaration
#   #select-8cc51b8a-371e-4bc9-905f-6f0c93893049-field Request type
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.adprime.com/us-privacy-rights-request'
CAPTCHA_TYPE = 'widget'

STATE_OF_RESIDENCE_FIELD = '//*[@id="select-58910863-afca-44ef-b7b7-7ef8b6a604a8-field"]'
FIRST_NAME_FIELD = '//*[@id="name-9dafc9b4-bc23-4a03-95dc-c3d2ba7f8088-fname-field"]'
LAST_NAME_FIELD = '//*[@id="name-9dafc9b4-bc23-4a03-95dc-c3d2ba7f8088-lname-field"]'
EMAIL_FIELD = '//*[@id="email-76cfcaf9-db15-4cc5-adea-6ba5a2be94de-field"]'
COMMENTS_FIELD = '//*[@id="textarea-7c9f6253-efb5-433c-8cc6-931c471baac0-field"]'
RELATIONSHIP_OTHER_CHECKBOX = '//input[@type="checkbox"][@value="Other"]'
PERJURY_DECLARATION_CHECKBOX = '//input[starts-with(@name, "checkbox-6580605b")]'
REQUEST_TYPE_DROPDOWN = '//*[@id="select-8cc51b8a-371e-4bc9-905f-6f0c93893049-field"]'
SUBMIT_BUTTON = '//button[contains(@class, "form-submit-button")]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: ["Right to Access/Data Portability", "Right to Know"],
    Right.RIGHT_TO_OPT_OUT: ["Right to Opt Out of Targeted Advertising", "Right to Opt Out of the Sale of Your Personal Data"],
    Right.RIGHT_TO_DELETE: "Right to Delete",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)
SERVES_NO_LAW_STATES = False  # the state list offers privacy-law states only


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    message = SuperScraper.request_statement([right], broker='Adprime')
    await SuperScraper.fill_fields(tab, {REQUEST_TYPE_DROPDOWN: entry})
    fields = {
        STATE_OF_RESIDENCE_FIELD: SuperScraper.STATE,
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        COMMENTS_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [RELATIONSHIP_OTHER_CHECKBOX, PERJURY_DECLARATION_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "State of residence": STATE_OF_RESIDENCE_FIELD,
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
    if SuperScraper.bail_if_state_unsupported(globals()):
        return

    options = SuperScraper.build_chromium_options()
    async with Chrome(options=options) as browser:
        tab = await browser.start()
        for right in rights:
            entries = RIGHT_MAP[right]
            for entry in (entries if isinstance(entries, list) else [entries]):
                await submit_request(tab, right, entry)


asyncio.run(main())
