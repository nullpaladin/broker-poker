# roundsky.com — Privacy information request form; some requests are confirmed by an emailed link.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_LIST_OF_THIRD_PARTIES, RIGHT_TO_DELETE.
# Name, birth date and declaration fields appear only for some request types.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #state                       State
#   #email                       Email
#   #phone1                      Phone area code
#   #phone2                      Phone exchange code
#   #phone3                      Phone line number
#   #first_name                  First name
#   #last_name                   Last name
#   #dob-month                   Birth month
#   #dob-day                     Birth day
#   #dob-year                    Birth year
#   #declaration                 Declaration of identity
#   #submitter-self              Submitting for myself
#   #actions-access              Access: specific pieces of information
#   #actions-opt_out             Opt-out of sale/sharing
#   #actions-delete              Deletion
#   #actions-know                Know categories of information
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.roundsky.com/privacy-information-request/'
CAPTCHA_TYPE = 'widget'

STATE_FIELD = '//*[@id="state"]'
EMAIL_FIELD = '//*[@id="email"]'
PHONE_AREA_CODE_FIELD = '//*[@id="phone1"]'
PHONE_EXCHANGE_CODE_FIELD = '//*[@id="phone2"]'
PHONE_LINE_NUMBER_FIELD = '//*[@id="phone3"]'
FIRST_NAME_FIELD = '//*[@id="first_name"]'
LAST_NAME_FIELD = '//*[@id="last_name"]'
BIRTH_MONTH_FIELD = '//*[@id="dob-month"]'
BIRTH_DAY_FIELD = '//*[@id="dob-day"]'
BIRTH_YEAR_FIELD = '//*[@id="dob-year"]'
DECLARATION_OF_IDENTITY_FIELD = '//*[@id="declaration"]'
SUBMITTING_FOR_MYSELF_CHECKBOX = '//*[@id="submitter-self"]'
ACCESS_SPECIFIC_PIECES_OF_INFORMATION_CH = '//*[@id="actions-access"]'
OPT_OUT_OF_SALE_SHARING_CHOICE = '//*[@id="actions-opt_out"]'
DELETION_CHOICE = '//*[@id="actions-delete"]'
KNOW_CATEGORIES_OF_INFORMATION_CHOICE = '//*[@id="actions-know"]'
SUBMIT_BUTTON = '//form[.//*[@id="state"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: ACCESS_SPECIFIC_PIECES_OF_INFORMATION_CH,
    Right.RIGHT_TO_OPT_OUT: OPT_OUT_OF_SALE_SHARING_CHOICE,
    Right.RIGHT_TO_LIST_OF_THIRD_PARTIES: KNOW_CATEGORIES_OF_INFORMATION_CHOICE,
    Right.RIGHT_TO_DELETE: DELETION_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Access: specific pieces of information": Right.RIGHT_TO_ACCESS,
    "Opt-out of sale/sharing": Right.RIGHT_TO_OPT_OUT,
    "Deletion": Right.RIGHT_TO_DELETE,
    "Know categories of information": Right.RIGHT_TO_LIST_OF_THIRD_PARTIES,
    "Correct inaccurate information": None,
    "Appeal a previous decision": None,
}
RIGHTS_OPTIONS_CSS = 'label[for="actions-access"], label:has(> #actions-access), label[for="actions-opt_out"], label:has(> #actions-opt_out), label[for="actions-delete"], label:has(> #actions-delete), label[for="actions-know"], label:has(> #actions-know), label[for="actions-correct"], label:has(> #actions-correct), label[for="actions-appeal"], label:has(> #actions-appeal)'


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    fields = {
        STATE_FIELD: SuperScraper.STATE,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_AREA_CODE_FIELD: (SuperScraper.PHONE_NUMBER or "")[-10:-7],
        PHONE_EXCHANGE_CODE_FIELD: (SuperScraper.PHONE_NUMBER or "")[-7:-4],
        PHONE_LINE_NUMBER_FIELD: (SuperScraper.PHONE_NUMBER or "")[-4:],
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        BIRTH_MONTH_FIELD: (SuperScraper.DATE_OF_BIRTH or "//").split("/")[1],
        BIRTH_DAY_FIELD: (SuperScraper.DATE_OF_BIRTH or "").split("/")[0],
        BIRTH_YEAR_FIELD: (SuperScraper.DATE_OF_BIRTH or "").split("/")[-1],
        DECLARATION_OF_IDENTITY_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, [*choices, SUBMITTING_FOR_MYSELF_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "State": STATE_FIELD,
            "Email": EMAIL_FIELD,
            "Phone area code": PHONE_AREA_CODE_FIELD,
            "Phone exchange code": PHONE_EXCHANGE_CODE_FIELD,
            "Phone line number": PHONE_LINE_NUMBER_FIELD,
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Birth month": BIRTH_MONTH_FIELD,
            "Birth day": BIRTH_DAY_FIELD,
            "Birth year": BIRTH_YEAR_FIELD,
            "Declaration of identity": DECLARATION_OF_IDENTITY_FIELD,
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
