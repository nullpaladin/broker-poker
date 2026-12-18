# exactmatch.io — Data privacy request page.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #inp_state                   State
#   #inp_fname                   First name
#   #inp_lname                   Last name
#   #inp_email                   Email
#   #inp_phone                   Phone number
#   #inp_street                  Street address
#   #inp_city                    City
#   #inp_zip                     ZIP code
#   //button[@role="combobox"]   Type of request
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://exactmatch.io/legal/opt-out'
CAPTCHA_TYPE = 'widget'

STATE_FIELD = '//*[@id="inp_state"]'
FIRST_NAME_FIELD = '//*[@id="inp_fname"]'
LAST_NAME_FIELD = '//*[@id="inp_lname"]'
EMAIL_FIELD = '//*[@id="inp_email"]'
PHONE_NUMBER_FIELD = '//*[@id="inp_phone"]'
STREET_ADDRESS_FIELD = '//*[@id="inp_street"]'
CITY_FIELD = '//*[@id="inp_city"]'
ZIP_CODE_FIELD = '//*[@id="inp_zip"]'
TYPE_OF_REQUEST_DROPDOWN = '//button[@role="combobox"]'
SUBMIT_BUTTON = '//form[.//*[@id="inp_state"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Access / receive a copy of my personal information",
    Right.RIGHT_TO_OPT_OUT: ["Opt-out of sale or sharing of personal information", "Opt-out of targeted advertising / profiling", "Limit use of sensitive personal information"],
    Right.RIGHT_TO_DELETE: "Delete my personal information",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Opt-out of sale or sharing of personal information": Right.RIGHT_TO_OPT_OUT,
    "Delete my personal information": Right.RIGHT_TO_DELETE,
    "Access / receive a copy of my personal information": Right.RIGHT_TO_ACCESS,
    "Correct inaccurate personal information": None,
    "Opt-out of targeted advertising / profiling": Right.RIGHT_TO_OPT_OUT,
    "Limit use of sensitive personal information": Right.RIGHT_TO_OPT_OUT,
    "Other": None,
}
RIGHTS_OPTIONS_CSS = '[role="option"]'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    await SuperScraper.click_item_by_xpath(tab, TYPE_OF_REQUEST_DROPDOWN, sleep=1)
    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)
    await SuperScraper.click_item_by_xpath(tab, f'//*[@role="option"][normalize-space()="{entry}"]', sleep=1)
    fields = {
        STATE_FIELD: SuperScraper.STATE,
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "State": STATE_FIELD,
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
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
