# fi-navigator.com — TrustSuperset form framed on fi-navigator.com/remove.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #email                       Email
#   #first_name                  First name
#   #last_name                   Last name
#   (//button[@role="combobox"])[1] Request type
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://dsr.trustsuperset.com/?orgId=aff4e71a-b6d9-43a4-864e-7351e5ab2b2d'
CAPTCHA_TYPE = 'widget'

EMAIL_FIELD = '//*[@id="email"]'
FIRST_NAME_FIELD = '//*[@id="first_name"]'
LAST_NAME_FIELD = '//*[@id="last_name"]'
REQUEST_TYPE_DROPDOWN = '(//button[@role="combobox"])[1]'
SUBMIT_BUTTON = '//form[.//*[@id="email"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Right to Data Portability",
    Right.RIGHT_TO_OPT_OUT: ["Right to Opt-out of Sales", "Right to Limit Sensitive Personal Information"],
    Right.RIGHT_TO_DELETE: "Right to Erasure",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Right to Erasure": Right.RIGHT_TO_DELETE,
    "Right to Rectification": None,
    "Right to Restrict Processing": None,
    "Right to Data Portability": Right.RIGHT_TO_ACCESS,
    "Right to Not be Subject to Automated Decision-Making": None,
    "Right to Opt-out of Sales": Right.RIGHT_TO_OPT_OUT,
    "Right to Limit Sensitive Personal Information": Right.RIGHT_TO_OPT_OUT,
}
RIGHTS_OPTIONS_CSS = '[role="option"]'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    await SuperScraper.click_item_by_xpath(tab, REQUEST_TYPE_DROPDOWN, sleep=1)
    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)
    await SuperScraper.click_item_by_xpath(tab, f'//*[@role="option"][normalize-space()="{entry}"]', sleep=1)
    fields = {
        EMAIL_FIELD: SuperScraper.EMAIL,
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Email": EMAIL_FIELD,
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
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
