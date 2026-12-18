# dcsinfosys.com — Privacy request page.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #Input_Name                  Full name
#   #Input_Email                 Email
#   #Input_State                 State
#   #Input_Comments              Comments
#   #Input_SubmittedFor          Myself
#   #Input_Access                Access my data or get a copy
#   #Input_Delete                Delete my data
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://privacy.dcsinfosys.com/Request'
CAPTCHA_TYPE = 'widget'

FULL_NAME_FIELD = '//*[@id="Input_Name"]'
EMAIL_FIELD = '//*[@id="Input_Email"]'
STATE_FIELD = '//*[@id="Input_State"]'
COMMENTS_FIELD = '//*[@id="Input_Comments"]'
MYSELF_CHECKBOX = '//*[@id="Input_SubmittedFor"]'
ACCESS_MY_DATA_OR_GET_A_COPY_CHOICE = '//*[@id="Input_Access"]'
DELETE_MY_DATA_CHOICE = '//*[@id="Input_Delete"]'
SUBMIT_BUTTON = '//form[.//*[@id="Input_Name"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: ACCESS_MY_DATA_OR_GET_A_COPY_CHOICE,
    Right.RIGHT_TO_DELETE: DELETE_MY_DATA_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Access my data or get a copy": Right.RIGHT_TO_ACCESS,
    "Delete my data": Right.RIGHT_TO_DELETE,
    "Report an inaccuracy": None,
}
RIGHTS_OPTIONS_CSS = 'label[for="Input_Access"], label:has(> #Input_Access), label[for="Input_Delete"], label:has(> #Input_Delete), label[for="Input_Correct"], label:has(> #Input_Correct)'


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    message = SuperScraper.request_statement(rights, broker='DCS Info Systems')
    fields = {
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
        EMAIL_FIELD: SuperScraper.EMAIL,
        STATE_FIELD: SuperScraper.STATE,
        COMMENTS_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, [*choices, MYSELF_CHECKBOX])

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

    input("Solve the CAPTCHA in the browser window, then press Enter to submit... ")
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
