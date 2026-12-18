# wealthfeed.com — Opt-out portal.
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# Access, correction and deletion requests go by email to privacy@wealthfeed.com.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #firstName                   First name
#   #lastName                    Last name
#   #email                       Email
#   #phone                       Phone number
#   #address.line1               Street address
#   #address.line2               Address line 2
#   #address.city                City
#   #address.postalCode          ZIP code
#   //button[starts-with(@id, "headlessui-listbox-button")] State
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://portal.wealthfeed.com/opt-out'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="firstName"]'
LAST_NAME_FIELD = '//*[@id="lastName"]'
EMAIL_FIELD = '//*[@id="email"]'
PHONE_NUMBER_FIELD = '//*[@id="phone"]'
STREET_ADDRESS_FIELD = '//*[@id="address.line1"]'
ADDRESS_LINE_FIELD = '//*[@id="address.line2"]'
CITY_FIELD = '//*[@id="address.city"]'
ZIP_CODE_FIELD = '//*[@id="address.postalCode"]'
STATE_DROPDOWN = '//button[starts-with(@id, "headlessui-listbox-button")]'
SUBMIT_BUTTON = '//button[@type="submit"]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: "this form",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    option_label = SuperScraper.STATE
    await SuperScraper.choose_dropdown_option_by_xpath(tab, STATE_DROPDOWN, f'//*[@role="option"][normalize-space()="{option_label}"]', sleep=1)
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        ADDRESS_LINE_FIELD: SuperScraper.ADDRESS_LINE_TWO,
        CITY_FIELD: SuperScraper.CITY,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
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
