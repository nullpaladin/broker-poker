# beaconterritory.com — Combined opt-out and delete form.
# Rights the form exposes: RIGHT_TO_DELETE.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# The one button both opts out and deletes, so it is only sent when deletion was asked for.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #firstName                   First name
#   #lastName                    Last name
#   #street                      Street address
#   #city                        City
#   #propertyState               State
#   #zip                         ZIP code
#   #phones                      Phone number
#   #email                       Email
#   #details                     Details
#   n=attest                     Accuracy attestation
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.beaconterritory.com/privacy-request/'

FIRST_NAME_FIELD = '//*[@id="firstName"]'
LAST_NAME_FIELD = '//*[@id="lastName"]'
STREET_ADDRESS_FIELD = '//*[@id="street"]'
CITY_FIELD = '//*[@id="city"]'
STATE_FIELD = '//*[@id="propertyState"]'
ZIP_CODE_FIELD = '//*[@id="zip"]'
PHONE_NUMBER_FIELD = '//*[@id="phones"]'
EMAIL_FIELD = '//*[@id="email"]'
DETAILS_FIELD = '//*[@id="details"]'
ACCURACY_ATTESTATION_CHECKBOX = '//*[@name="attest"]'
SUBMIT_BUTTON = '//form[.//*[@id="firstName"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_DELETE: "this form",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    message = SuperScraper.request_statement(rights, broker='Beacon Territory')
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        EMAIL_FIELD: SuperScraper.EMAIL,
        DETAILS_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [ACCURACY_ATTESTATION_CHECKBOX])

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
