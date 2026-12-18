# thedatagroup.com — Ninja Forms consumer opt-out form.
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #nf-field-37_1               First name
#   #nf-field-38_1               Last name
#   #nf-field-39_1               Street address
#   #nf-field-40_1               City
#   #nf-field-41_1               State
#   #nf-field-42_1               ZIP code
#   #nf-field-43_1               Email
#   #nf-field-44_1               Phone number
#   #nf-field-45_1               Acknowledgement
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://thedatagroup.com/privacy/consumer-optout-request-form/'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="nf-field-37_1"]'
LAST_NAME_FIELD = '//*[@id="nf-field-38_1"]'
STREET_ADDRESS_FIELD = '//*[@id="nf-field-39_1"]'
CITY_FIELD = '//*[@id="nf-field-40_1"]'
STATE_FIELD = '//*[@id="nf-field-41_1"]'
ZIP_CODE_FIELD = '//*[@id="nf-field-42_1"]'
EMAIL_FIELD = '//*[@id="nf-field-43_1"]'
PHONE_NUMBER_FIELD = '//*[@id="nf-field-44_1"]'
ACKNOWLEDGEMENT_CHECKBOX = '//*[@id="nf-field-45_1"]'
SUBMIT_BUTTON = '//*[@id="nf-field-46_1"]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: "this form",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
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
