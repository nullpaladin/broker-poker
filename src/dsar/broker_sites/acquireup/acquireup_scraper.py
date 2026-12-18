# acquireup.com — Opt-out portal linked from acquireup.com/ccpa.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #contact-email               Email
#   #first-name                  First name
#   #last-name                   Last name
#   #street-address              Street address
#   #city                        City
#   #state                       State
#   #zip                         ZIP code
#   #birth_month                 Birth month
#   #birth_year                  Birth year
#   #signature                   Signature
#   //input[@type="checkbox" and not(@name="request_information" Declaration
#   //input[@name="request_information"] RIGHT_TO_ACCESS choice
#   //input[@name="delete_my_record"] RIGHT_TO_DELETE choice
#   //input[@name="opt_out"]     RIGHT_TO_OPT_OUT choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://d3b1yz3rpcl3c6.cloudfront.net/'
CAPTCHA_TYPE = 'widget'

EMAIL_FIELD = '//*[@id="contact-email"]'
FIRST_NAME_FIELD = '//*[@id="first-name"]'
LAST_NAME_FIELD = '//*[@id="last-name"]'
STREET_ADDRESS_FIELD = '//*[@id="street-address"]'
CITY_FIELD = '//*[@id="city"]'
STATE_FIELD = '//*[@id="state"]'
ZIP_CODE_FIELD = '//*[@id="zip"]'
BIRTH_MONTH_FIELD = '//*[@id="birth_month"]'
BIRTH_YEAR_FIELD = '//*[@id="birth_year"]'
SIGNATURE_FIELD = '//*[@id="signature"]'
DECLARATION_CHECKBOX = '//input[@type="checkbox" and not(@name="request_information" or @name="delete_my_record" or @name="opt_out")]'
RIGHT_TO_ACCESS_CHOICE = '//input[@name="request_information"]'
RIGHT_TO_DELETE_CHOICE = '//input[@name="delete_my_record"]'
RIGHT_TO_OPT_OUT_CHOICE = '//input[@name="opt_out"]'
SUBMIT_BUTTON = '//button[normalize-space()="Submit"] | //input[@type="submit"]'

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
        EMAIL_FIELD: SuperScraper.EMAIL,
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE_ABBREVIATED,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        BIRTH_MONTH_FIELD: (SuperScraper.DATE_OF_BIRTH or "//").split("/")[1],
        BIRTH_YEAR_FIELD: (SuperScraper.DATE_OF_BIRTH or "").split("/")[-1],
        SIGNATURE_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
    }
    # Most fields only exist once a request type is selected.
    await SuperScraper.check_boxes(tab, [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])])
    await asyncio.sleep(2)
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [DECLARATION_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Email": EMAIL_FIELD,
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
            "Birth month": BIRTH_MONTH_FIELD,
            "Birth year": BIRTH_YEAR_FIELD,
            "Signature": SIGNATURE_FIELD,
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
