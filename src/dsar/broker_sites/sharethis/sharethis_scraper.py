# sharethis.com — Data subject request form keyed on an email address.
# Rights the form exposes: RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Access requests go by email to access@sharethis.com; the form covers opt-out and deletion only.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #enter-email                 Email
#   //input[@name="type-of-request"][@value="opt-out"] RIGHT_TO_OPT_OUT choice
#   //input[@name="type-of-request"][@value="deletion"] RIGHT_TO_DELETE choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://sharethis.com/data-subject-privacy-request/'
CAPTCHA_TYPE = 'widget'

EMAIL_FIELD = '//*[@id="enter-email"]'
RIGHT_TO_OPT_OUT_CHOICE = '//input[@name="type-of-request"][@value="opt-out"]'
RIGHT_TO_DELETE_CHOICE = '//input[@name="type-of-request"][@value="deletion"]'
SUBMIT_BUTTON = '//*[@id="privacy-save-email"]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: RIGHT_TO_OPT_OUT_CHOICE,
    Right.RIGHT_TO_DELETE: RIGHT_TO_DELETE_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Opt-out of our use of your hashed email address (HEM) for ad targeting, profiling and/or sale/share.": Right.RIGHT_TO_OPT_OUT,
    "Delete your personal data under applicable privacy laws, which will also result in the opt-out of our use of your hashed email address for ad targeting, profiling and/or sale/share.": Right.RIGHT_TO_DELETE,
    "Correct your personal data under applicable privacy laws. We treat any request to correct as a request to delete.": None,
}
RIGHTS_OPTIONS_CSS = 'label:has(> input[name="type-of-request"])'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    await SuperScraper.check_boxes(tab, [entry])
    fields = {
        EMAIL_FIELD: SuperScraper.EMAIL,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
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
