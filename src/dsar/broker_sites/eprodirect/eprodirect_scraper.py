# eprodirect.com — "Do not sell my personal information" form.
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #wpforms-208196-field_2      Email
#   #wpforms-208196-field_7      Street address
#   #wpforms-208196-field_7-address2 Address line 2
#   #wpforms-208196-field_7-city City
#   #wpforms-208196-field_7-state State
#   #wpforms-208196-field_7-postal ZIP code
#   #wpforms-208196-field_8_1    Do not sell confirmation
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.eprodirect.com/do-not-sell-my-personal-information/'
CAPTCHA_TYPE = 'widget'

EMAIL_FIELD = '//*[@id="wpforms-208196-field_2"]'
STREET_ADDRESS_FIELD = '//*[@id="wpforms-208196-field_7"]'
ADDRESS_LINE_FIELD = '//*[@id="wpforms-208196-field_7-address2"]'
CITY_FIELD = '//*[@id="wpforms-208196-field_7-city"]'
STATE_FIELD = '//*[@id="wpforms-208196-field_7-state"]'
ZIP_CODE_FIELD = '//*[@id="wpforms-208196-field_7-postal"]'
DO_NOT_SELL_CONFIRMATION_CHECKBOX = '//*[@id="wpforms-208196-field_8_1"]'
SUBMIT_BUTTON = '//form[.//*[@id="wpforms-208196-field_2"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: "this form",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    fields = {
        EMAIL_FIELD: SuperScraper.EMAIL,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        ADDRESS_LINE_FIELD: SuperScraper.ADDRESS_LINE_TWO,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [DO_NOT_SELL_CONFIRMATION_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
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
