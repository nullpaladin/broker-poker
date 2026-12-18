# fivestarrated.com — Do-not-sell and deletion form.
# Rights the form exposes: RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #FirstName                   First name
#   #LastName                    Last name
#   #Emails                      Email
#   #PhoneNumbers                Phone number
#   #StreetAddress               Street address
#   #StateOfResidence            State
#   #ZipCode                     ZIP code
#   #DeletePersonalInformation   Delete My Personal Information
#   #DoNotSellPersonalInformation Do Not Sell My Personal Information
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.fivestarrated.com/do-not-sell'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="FirstName"]'
LAST_NAME_FIELD = '//*[@id="LastName"]'
EMAIL_FIELD = '//*[@id="Emails"]'
PHONE_NUMBER_FIELD = '//*[@id="PhoneNumbers"]'
STREET_ADDRESS_FIELD = '//*[@id="StreetAddress"]'
STATE_FIELD = '//*[@id="StateOfResidence"]'
ZIP_CODE_FIELD = '//*[@id="ZipCode"]'
DELETE_MY_PERSONAL_INFORMATION_CHOICE = '//*[@id="DeletePersonalInformation"]'
DO_NOT_SELL_MY_PERSONAL_INFORMATION_CHOI = '//*[@id="DoNotSellPersonalInformation"]'
SUBMIT_BUTTON = '//form[.//*[@id="FirstName"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: DO_NOT_SELL_MY_PERSONAL_INFORMATION_CHOI,
    Right.RIGHT_TO_DELETE: DELETE_MY_PERSONAL_INFORMATION_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Delete My Personal Information": Right.RIGHT_TO_DELETE,
    "Do Not Sell My Personal Information": Right.RIGHT_TO_OPT_OUT,
}
RIGHTS_OPTIONS_CSS = 'label[for="DeletePersonalInformation"], label:has(> #DeletePersonalInformation), label[for="DoNotSellPersonalInformation"], label:has(> #DoNotSellPersonalInformation)'


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        STATE_FIELD: SuperScraper.STATE if SuperScraper.STATE in ['California', 'Colorado', 'Connecticut', 'Utah', 'Virginia'] else 'Other',
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, choices)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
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
