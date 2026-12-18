# specialistsmarketingsolutions.com — Do-not-sell or share form.
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# The arithmetic "certify" question is left for the person to answer during the CAPTCHA pause.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #form-field-name             First name
#   #form-field-field_e6e6c62    Last name
#   #form-field-field_5d9cdd7    Street address
#   #form-field-field_99b1a8c    City
#   #form-field-field_381c82b    State
#   #form-field-field_a96c3f7    ZIP code
#   #form-field-email            Email
#   #form-field-field_7b59670    Confirm email
#   #form-field-field_4a767e5    Phone number
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://specialistsmarketingsolutions.com/do-not-sell-or-share-my-personal-information/'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="form-field-name"]'
LAST_NAME_FIELD = '//*[@id="form-field-field_e6e6c62"]'
STREET_ADDRESS_FIELD = '//*[@id="form-field-field_5d9cdd7"]'
CITY_FIELD = '//*[@id="form-field-field_99b1a8c"]'
STATE_FIELD = '//*[@id="form-field-field_381c82b"]'
ZIP_CODE_FIELD = '//*[@id="form-field-field_a96c3f7"]'
EMAIL_FIELD = '//*[@id="form-field-email"]'
CONFIRM_EMAIL_FIELD = '//*[@id="form-field-field_7b59670"]'
PHONE_NUMBER_FIELD = '//*[@id="form-field-field_4a767e5"]'
SUBMIT_BUTTON = '//form[.//*[@id="form-field-field_e6e6c62"]]//button[@type="submit"]'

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
        STATE_FIELD: SuperScraper.STATE_ABBREVIATED,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        EMAIL_FIELD: SuperScraper.EMAIL,
        CONFIRM_EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
            "Email": EMAIL_FIELD,
            "Confirm email": CONFIRM_EMAIL_FIELD,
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
