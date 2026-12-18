# anomalysix.com — Squarespace opt-out form; the device type is answered "Email Address".
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   //input[contains(@id, "-fname-field")] First name
#   //input[contains(@id, "-lname-field")] Last name
#   //input[@type="email"]       Email
#   //input[contains(@id, "-line1-field")] Street address
#   //input[contains(@id, "-city-field")] City
#   //input[contains(@id, "-state-field")] State
#   //input[contains(@id, "-zip-field")] ZIP code
#   //select[contains(@id, "select-")] Device type
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.anomalysix.com/opt-out'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//input[contains(@id, "-fname-field")]'
LAST_NAME_FIELD = '//input[contains(@id, "-lname-field")]'
EMAIL_FIELD = '//input[@type="email"]'
STREET_ADDRESS_FIELD = '//input[contains(@id, "-line1-field")]'
CITY_FIELD = '//input[contains(@id, "-city-field")]'
STATE_FIELD = '//input[contains(@id, "-state-field")]'
ZIP_CODE_FIELD = '//input[contains(@id, "-zip-field")]'
DEVICE_TYPE_FIELD = '//select[contains(@id, "select-")]'
SUBMIT_BUTTON = '//form[.//input[contains(@id, "-fname-field")]]//*[@type="submit" or (self::button and not(@type="button"))]'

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
        EMAIL_FIELD: SuperScraper.EMAIL,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        DEVICE_TYPE_FIELD: "Email Address",
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
            "Device type": DEVICE_TYPE_FIELD,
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
