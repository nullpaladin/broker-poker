# batchdata.io — "Your privacy choices" form with one radio button per request.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_LIST_OF_THIRD_PARTIES, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #form-field-FirstName        First name
#   #form-field-LastName         Last name
#   #form-field-Email            Email
#   #form-field-Address          Street address
#   #form-field-City             City
#   #form-field-State            State
#   #form-field-Zip              ZIP code
#   #form-field-Phone            Phone number
#   #form-field-RightExercised-1 Myself
#   #form-field-field_a4079d9-5  Send me a portable copy
#   #form-field-field_a4079d9-4  Show me what you have
#   #form-field-field_a4079d9-7  Delete my information
#   #form-field-field_a4079d9-1  Don't sell or share my information
#   #form-field-field_a4079d9-2  Don't use it for targeted advertising
#   #form-field-field_a4079d9-3  Don't use it for profiling
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://batchdata.io/your-privacy-choices'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="form-field-FirstName"]'
LAST_NAME_FIELD = '//*[@id="form-field-LastName"]'
EMAIL_FIELD = '//*[@id="form-field-Email"]'
STREET_ADDRESS_FIELD = '//*[@id="form-field-Address"]'
CITY_FIELD = '//*[@id="form-field-City"]'
STATE_FIELD = '//*[@id="form-field-State"]'
ZIP_CODE_FIELD = '//*[@id="form-field-Zip"]'
PHONE_NUMBER_FIELD = '//*[@id="form-field-Phone"]'
MYSELF_CHECKBOX = '//*[@id="form-field-RightExercised-1"]'
SEND_ME_A_PORTABLE_COPY_CHOICE = '//*[@id="form-field-field_a4079d9-5"]'
SHOW_ME_WHAT_YOU_HAVE_CHOICE = '//*[@id="form-field-field_a4079d9-4"]'
DELETE_MY_INFORMATION_CHOICE = '//*[@id="form-field-field_a4079d9-7"]'
DON_T_SELL_OR_SHARE_MY_INFORMATION_CHOIC = '//*[@id="form-field-field_a4079d9-1"]'
DON_T_USE_IT_FOR_TARGETED_ADVERTISING_CH = '//*[@id="form-field-field_a4079d9-2"]'
DON_T_USE_IT_FOR_PROFILING_CHOICE = '//*[@id="form-field-field_a4079d9-3"]'
SUBMIT_BUTTON = '//form[.//*[@id="form-field-FirstName"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: SEND_ME_A_PORTABLE_COPY_CHOICE,
    Right.RIGHT_TO_OPT_OUT: [DON_T_SELL_OR_SHARE_MY_INFORMATION_CHOIC, DON_T_USE_IT_FOR_TARGETED_ADVERTISING_CH, DON_T_USE_IT_FOR_PROFILING_CHOICE],
    Right.RIGHT_TO_LIST_OF_THIRD_PARTIES: SHOW_ME_WHAT_YOU_HAVE_CHOICE,
    Right.RIGHT_TO_DELETE: DELETE_MY_INFORMATION_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Send me a portable copy": Right.RIGHT_TO_ACCESS,
    "Show me what you have": Right.RIGHT_TO_LIST_OF_THIRD_PARTIES,
    "Delete my information": Right.RIGHT_TO_DELETE,
    "Don't sell or share my information": Right.RIGHT_TO_OPT_OUT,
    "Don't use it for targeted advertising": Right.RIGHT_TO_OPT_OUT,
    "Don't use it for profiling": Right.RIGHT_TO_OPT_OUT,
    "Correct something": None,
    "Covered Person suppression — judges, law enforcement, prosecutors, New Jersey child protective investigators, and their households": None,
    "Appeal a previous decision": None,
}
RIGHTS_OPTIONS_CSS = 'label[for="form-field-field_a4079d9-5"], label:has(> #form-field-field_a4079d9-5), label[for="form-field-field_a4079d9-4"], label:has(> #form-field-field_a4079d9-4), label[for="form-field-field_a4079d9-7"], label:has(> #form-field-field_a4079d9-7), label[for="form-field-field_a4079d9-1"], label:has(> #form-field-field_a4079d9-1), label[for="form-field-field_a4079d9-2"], label:has(> #form-field-field_a4079d9-2), label[for="form-field-field_a4079d9-3"], label:has(> #form-field-field_a4079d9-3), label[for="form-field-field_a4079d9-6"], label:has(> #form-field-field_a4079d9-6), label[for="form-field-field_a4079d9-8"], label:has(> #form-field-field_a4079d9-8), label[for="form-field-field_a4079d9-9"], label:has(> #form-field-field_a4079d9-9)'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    await SuperScraper.check_boxes(tab, [entry])
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE,
        ZIP_CODE_FIELD: SuperScraper.ZIP_CODE,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [MYSELF_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
            "ZIP code": ZIP_CODE_FIELD,
        })
    if not await tab.find(xpath=SUBMIT_BUTTON, raise_exc=False):
        print(f"{SuperScraper.OOPS} The submit button was not found.")

    if SuperScraper.DRY_RUN:
        await SuperScraper.screenshot(tab, f"dry_run_{right.value}")
        print(f"DRY RUN: would submit {right.name} for {SuperScraper.EMAIL}")
        return

    input("Solve the CAPTCHA in the browser window, then press Enter to submit... ")
    await SuperScraper.click_item_by_xpath(tab, SUBMIT_BUTTON, sleep=1)
    await asyncio.sleep(5)
    print(f"Submitted {right.name} for {SuperScraper.EMAIL} — confirm in the browser.")


async def main():
    SuperScraper()
    rights = SuperScraper.rights_to_exercise(RIGHT_MAP)
    if not rights:
        print("No requested privacy rights apply to this form — nothing to do.")
        return

    options = SuperScraper.build_chromium_options()
    async with Chrome(options=options) as browser:
        tab = await browser.start()
        for right in rights:
            entries = RIGHT_MAP[right]
            for entry in (entries if isinstance(entries, list) else [entries]):
                await submit_request(tab, right, entry)


asyncio.run(main())
