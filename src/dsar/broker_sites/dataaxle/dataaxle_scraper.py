# data-axle.com (exactdata.com) — Gravity Forms privacy rights request used by Data Axle and Exact Data.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #input_4_1                   First name
#   #input_4_3                   Last name
#   #input_4_14_1                Street address
#   #input_4_14_2                Address line 2
#   #input_4_14_3                City
#   #input_4_14_4                State
#   #input_4_14_5                ZIP code
#   #input_4_9                   Email
#   #input_4_10                  Phone number
#   #choice_4_13_1               Acknowledgement
#   #input_4_11                  Privacy choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.data-axle.com/privacy-rights-request/'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="input_4_1"]'
LAST_NAME_FIELD = '//*[@id="input_4_3"]'
STREET_ADDRESS_FIELD = '//*[@id="input_4_14_1"]'
ADDRESS_LINE_FIELD = '//*[@id="input_4_14_2"]'
CITY_FIELD = '//*[@id="input_4_14_3"]'
STATE_FIELD = '//*[@id="input_4_14_4"]'
ZIP_CODE_FIELD = '//*[@id="input_4_14_5"]'
EMAIL_FIELD = '//*[@id="input_4_9"]'
PHONE_NUMBER_FIELD = '//*[@id="input_4_10"]'
ACKNOWLEDGEMENT_CHECKBOX = '//*[@id="choice_4_13_1"]'
PRIVACY_CHOICE_DROPDOWN = '//*[@id="input_4_11"]'
SUBMIT_BUTTON = '//form[.//*[@id="input_4_1"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Request to access",
    Right.RIGHT_TO_OPT_OUT: ["Request to opt out of sale/sharing", "Request to limit use/disclosure of sensitive personal information"],
    Right.RIGHT_TO_DELETE: "Request to delete",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Privacy Choice *": None,
    "Request to opt out of sale/sharing": Right.RIGHT_TO_OPT_OUT,
    "Request to correct inaccuracies": None,
    "Request to delete": Right.RIGHT_TO_DELETE,
    "Request to access": Right.RIGHT_TO_ACCESS,
    "Request to limit use/disclosure of sensitive personal information": Right.RIGHT_TO_OPT_OUT,
}
RIGHTS_OPTIONS_CSS = '#input_4_11 option'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    await SuperScraper.fill_fields(tab, {PRIVACY_CHOICE_DROPDOWN: entry})
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        ADDRESS_LINE_FIELD: SuperScraper.ADDRESS_LINE_TWO,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [ACKNOWLEDGEMENT_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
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
