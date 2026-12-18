# acronymix.com — Privacy request form with one checkbox per right.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #first_name                  First name
#   #last_name                   Last name
#   #address                     Street address
#   #city                        City
#   #state                       State
#   #postal_code                 ZIP code
#   #phone                       Phone number
#   #email                       Email
#   //input[@placeholder="DD / MM / YYYY"] Date of birth
#   //input[@value="Request a copy of my personal information"] RIGHT_TO_ACCESS choice
#   //input[@value="Delete my personal information"] RIGHT_TO_DELETE choice
#   //input[@value="Opt out of sale or sharing of my personal in RIGHT_TO_OPT_OUT choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://acronymix.com/privacy-request'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="first_name"]'
LAST_NAME_FIELD = '//*[@id="last_name"]'
STREET_ADDRESS_FIELD = '//*[@id="address"]'
CITY_FIELD = '//*[@id="city"]'
STATE_FIELD = '//*[@id="state"]'
ZIP_CODE_FIELD = '//*[@id="postal_code"]'
PHONE_NUMBER_FIELD = '//*[@id="phone"]'
EMAIL_FIELD = '//*[@id="email"]'
DATE_OF_BIRTH_FIELD = '//input[@placeholder="DD / MM / YYYY"]'
RIGHT_TO_ACCESS_CHOICE = '//input[@value="Request a copy of my personal information"]'
RIGHT_TO_DELETE_CHOICE = '//input[@value="Delete my personal information"]'
RIGHT_TO_OPT_OUT_CHOICE = '//input[@value="Opt out of sale or sharing of my personal information"]'
SUBMIT_BUTTON = '//button[@type="submit"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: RIGHT_TO_ACCESS_CHOICE,
    Right.RIGHT_TO_OPT_OUT: RIGHT_TO_OPT_OUT_CHOICE,
    Right.RIGHT_TO_DELETE: RIGHT_TO_DELETE_CHOICE,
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
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        EMAIL_FIELD: SuperScraper.EMAIL,
        DATE_OF_BIRTH_FIELD: SuperScraper.DATE_OF_BIRTH,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, choices)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
            "Email": EMAIL_FIELD,
            "Date of birth": DATE_OF_BIRTH_FIELD,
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
