# feedzai.com — Data subject request form written for the GDPR.
# Rights the form exposes: RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #first_name                  First name
#   #last_name                   Last name
#   #email                       Email
#   #phone                       Phone number
#   #current_street              Street address
#   #current_city                City
#   #current_state               State
#   #current_postcode            ZIP code
#   #current_country             Country
#   #request_details             Details
#   #is_data_subject-yes         I am the data subject
#   #gdpr_rights-deletion        The right to erasure/deletion
#   #gdpr_rights-object          The right to object
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://dsr-form.feedzai.cloud/#/dsar'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="first_name"]'
LAST_NAME_FIELD = '//*[@id="last_name"]'
EMAIL_FIELD = '//*[@id="email"]'
PHONE_NUMBER_FIELD = '//*[@id="phone"]'
STREET_ADDRESS_FIELD = '//*[@id="current_street"]'
CITY_FIELD = '//*[@id="current_city"]'
STATE_FIELD = '//*[@id="current_state"]'
ZIP_CODE_FIELD = '//*[@id="current_postcode"]'
COUNTRY_FIELD = '//*[@id="current_country"]'
DETAILS_FIELD = '//*[@id="request_details"]'
I_AM_THE_DATA_SUBJECT_CHECKBOX = '//*[@id="is_data_subject-yes"]'
THE_RIGHT_TO_ERASURE_DELETION_CHOICE = '//*[@id="gdpr_rights-deletion"]'
THE_RIGHT_TO_OBJECT_CHOICE = '//*[@id="gdpr_rights-object"]'
SUBMIT_BUTTON = '//form[.//*[@id="first_name"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: THE_RIGHT_TO_OBJECT_CHOICE,
    Right.RIGHT_TO_DELETE: THE_RIGHT_TO_ERASURE_DELETION_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "The right to erasure/deletion": Right.RIGHT_TO_DELETE,
    "The right to object": Right.RIGHT_TO_OPT_OUT,
}
RIGHTS_OPTIONS_CSS = 'label[for="gdpr_rights-deletion"], label:has(> #gdpr_rights-deletion), label[for="gdpr_rights-object"], label:has(> #gdpr_rights-object)'


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    message = SuperScraper.request_statement(rights, broker='Feedzai')
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        COUNTRY_FIELD: "United States",
        DETAILS_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, [*choices, I_AM_THE_DATA_SUBJECT_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
            "Country": COUNTRY_FIELD,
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
