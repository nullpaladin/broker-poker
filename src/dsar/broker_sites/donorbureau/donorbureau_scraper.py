# donorbureau.com — Contact removal form, with an extra checkbox for deletion.
# Rights the form exposes: RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Removal of contact information is the opt-out; "Delete Data" adds deletion.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #Email                       Email
#   #Cellphone                   Phone number
#   #First                       First name
#   #Last                        Last name
#   #Street                      Street address
#   #Address2                    Address line 2
#   #City                        City
#   #State                       State
#   #Zip                         ZIP code
#   #EmailConfirm                Email confirmation of my request
#   #IsRTD                       RIGHT_TO_DELETE choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://optout.donorbureau.com/optout?source=donorbureau.com'

EMAIL_FIELD = '//*[@id="Email"]'
PHONE_NUMBER_FIELD = '//*[@id="Cellphone"]'
FIRST_NAME_FIELD = '//*[@id="First"]'
LAST_NAME_FIELD = '//*[@id="Last"]'
STREET_ADDRESS_FIELD = '//*[@id="Street"]'
ADDRESS_LINE_FIELD = '//*[@id="Address2"]'
CITY_FIELD = '//*[@id="City"]'
STATE_FIELD = '//*[@id="State"]'
ZIP_CODE_FIELD = '//*[@id="Zip"]'
EMAIL_CONFIRMATION_OF_MY_REQUEST_CHOICE = '//*[@id="EmailConfirm"]'
RIGHT_TO_DELETE_CHOICE = '//*[@id="IsRTD"]'
SUBMIT_BUTTON = '//input[@type="submit"]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: EMAIL_CONFIRMATION_OF_MY_REQUEST_CHOICE,
    Right.RIGHT_TO_DELETE: RIGHT_TO_DELETE_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Email confirmation of my request": Right.RIGHT_TO_OPT_OUT,
}
RIGHTS_OPTIONS_CSS = 'label[for="EmailConfirm"], label:has(> #EmailConfirm), label[for="IsRTD"], label:has(> #IsRTD)'


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    fields = {
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        ADDRESS_LINE_FIELD: SuperScraper.ADDRESS_LINE_TWO,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE_ABBREVIATED,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, choices)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Email": EMAIL_FIELD,
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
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
