# lscmarketinggroup.com — Marketing opt-out form.
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# A title is required; "Other" is chosen so none is guessed. The opt-out segment sent is Mailing.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #wpforms-240771-field_1      Who is opting out
#   #wpforms-240771-field_3      First name
#   #wpforms-240771-field_3-last Last name
#   #wpforms-240771-field_4      Phone number
#   #wpforms-240771-field_5      Street address
#   #wpforms-240771-field_5-address2 Address line 2
#   #wpforms-240771-field_5-city City
#   #wpforms-240771-field_5-state State
#   #wpforms-240771-field_5-postal ZIP code
#   #wpforms-240771-field_6      Email
#   #wpforms-240771-field_7      Opt-out segment
#   #wpforms-240771-field_2_6    Title: Other
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://lscmarketinggroup.com/ccpa-form/'
CAPTCHA_TYPE = 'widget'

WHO_IS_OPTING_OUT_FIELD = '//*[@id="wpforms-240771-field_1"]'
FIRST_NAME_FIELD = '//*[@id="wpforms-240771-field_3"]'
LAST_NAME_FIELD = '//*[@id="wpforms-240771-field_3-last"]'
PHONE_NUMBER_FIELD = '//*[@id="wpforms-240771-field_4"]'
STREET_ADDRESS_FIELD = '//*[@id="wpforms-240771-field_5"]'
ADDRESS_LINE_FIELD = '//*[@id="wpforms-240771-field_5-address2"]'
CITY_FIELD = '//*[@id="wpforms-240771-field_5-city"]'
STATE_FIELD = '//*[@id="wpforms-240771-field_5-state"]'
ZIP_CODE_FIELD = '//*[@id="wpforms-240771-field_5-postal"]'
EMAIL_FIELD = '//*[@id="wpforms-240771-field_6"]'
OPT_OUT_SEGMENT_FIELD = '//*[@id="wpforms-240771-field_7"]'
TITLE_OTHER_CHECKBOX = '//*[@id="wpforms-240771-field_2_6"]'
SUBMIT_BUTTON = '//form[.//*[@id="wpforms-240771-field_1"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: "this form",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    fields = {
        WHO_IS_OPTING_OUT_FIELD: "Myself",
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        ADDRESS_LINE_FIELD: SuperScraper.ADDRESS_LINE_TWO,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        EMAIL_FIELD: SuperScraper.EMAIL,
        OPT_OUT_SEGMENT_FIELD: "Mailing",
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [TITLE_OTHER_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Who is opting out": WHO_IS_OPTING_OUT_FIELD,
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
            "Email": EMAIL_FIELD,
            "Opt-out segment": OPT_OUT_SEGMENT_FIELD,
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
