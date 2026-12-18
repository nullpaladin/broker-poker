# agedsolarleads.com — Gravity Forms "do not sell or share" page.
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #input_2_3                   First name
#   #input_2_4                   Last name
#   #input_2_6_1                 Street address
#   #input_2_6_2                 Address line 2
#   #input_2_6_3                 City
#   #input_2_6_4                 State
#   #input_2_6_5                 ZIP code
#   #input_2_6_6                 Country
#   #input_2_7                   Phone number
#   #input_2_1                   Email
#   #input_2_5                   Comments
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://agedsolarleads.com/do-not-sell-or-share-my-information/'

FIRST_NAME_FIELD = '//*[@id="input_2_3"]'
LAST_NAME_FIELD = '//*[@id="input_2_4"]'
STREET_ADDRESS_FIELD = '//*[@id="input_2_6_1"]'
ADDRESS_LINE_FIELD = '//*[@id="input_2_6_2"]'
CITY_FIELD = '//*[@id="input_2_6_3"]'
STATE_FIELD = '//*[@id="input_2_6_4"]'
ZIP_CODE_FIELD = '//*[@id="input_2_6_5"]'
COUNTRY_FIELD = '//*[@id="input_2_6_6"]'
PHONE_NUMBER_FIELD = '//*[@id="input_2_7"]'
EMAIL_FIELD = '//*[@id="input_2_1"]'
COMMENTS_FIELD = '//*[@id="input_2_5"]'
SUBMIT_BUTTON = '//form[.//*[@id="input_2_3"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: "this form",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    message = SuperScraper.request_statement(rights, broker='Aged Solar Leads')
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        ADDRESS_LINE_FIELD: SuperScraper.ADDRESS_LINE_TWO,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        COUNTRY_FIELD: "United States",
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        EMAIL_FIELD: SuperScraper.EMAIL,
        COMMENTS_FIELD: message,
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
            "Country": COUNTRY_FIELD,
            "Email": EMAIL_FIELD,
        })
    if not await tab.find(xpath=SUBMIT_BUTTON, raise_exc=False):
        print(f"{SuperScraper.OOPS} The submit button was not found.")

    if SuperScraper.DRY_RUN:
        await SuperScraper.screenshot(tab, "dry_run")
        print(f"DRY RUN: would submit {', '.join(right.name for right in rights)} for {SuperScraper.EMAIL}")
        return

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
