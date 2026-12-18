# policeconduct.org — Data subject access request form.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_LIST_OF_THIRD_PARTIES, RIGHT_TO_DELETE.
# The law list has no entry for most states, so "Other" is chosen.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #dsarName                    Full name
#   #dsarEmail                   Email
#   #dsarPhone                   Phone number
#   #dsarLaw                     Law relied on
#   #requestAsPersonal           Requesting for myself
#   #confirmAccurate             Accuracy declaration
#   #confirmDeletion             Deletion is irreversible
#   #confirmEmail                Email validation notice
#   #confirmPublicRecords        Public records notice
#   #actionAccess                Access my personal information
#   #actionKnow                  Know what information is being collected from me
#   #actionDelete                Have my information deleted
#   #actionOptOut                Opt out of having my data sold to third parties
#   #actionAdvertising           Opt out of having my data shared for cross-context behaviora
#   #actionSensitive             Limit the use and disclosure of my sensitive personal inform
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.policeconduct.org/legal-notice/data-subject-access-request/'
CAPTCHA_TYPE = 'widget'

FULL_NAME_FIELD = '//*[@id="dsarName"]'
EMAIL_FIELD = '//*[@id="dsarEmail"]'
PHONE_NUMBER_FIELD = '//*[@id="dsarPhone"]'
LAW_RELIED_ON_FIELD = '//*[@id="dsarLaw"]'
REQUESTING_FOR_MYSELF_CHECKBOX = '//*[@id="requestAsPersonal"]'
ACCURACY_DECLARATION_CHECKBOX = '//*[@id="confirmAccurate"]'
DELETION_IS_IRREVERSIBLE_CHECKBOX = '//*[@id="confirmDeletion"]'
EMAIL_VALIDATION_NOTICE_CHECKBOX = '//*[@id="confirmEmail"]'
PUBLIC_RECORDS_NOTICE_CHECKBOX = '//*[@id="confirmPublicRecords"]'
ACCESS_MY_PERSONAL_INFORMATION_CHOICE = '//*[@id="actionAccess"]'
KNOW_WHAT_INFORMATION_IS_BEING_COLLECTED = '//*[@id="actionKnow"]'
HAVE_MY_INFORMATION_DELETED_CHOICE = '//*[@id="actionDelete"]'
OPT_OUT_OF_HAVING_MY_DATA_SOLD_TO_THIRD_ = '//*[@id="actionOptOut"]'
OPT_OUT_OF_HAVING_MY_DATA_SHARED_FOR_CRO = '//*[@id="actionAdvertising"]'
LIMIT_THE_USE_AND_DISCLOSURE_OF_MY_SENSI = '//*[@id="actionSensitive"]'
SUBMIT_BUTTON = '//form[.//*[@id="dsarName"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: ACCESS_MY_PERSONAL_INFORMATION_CHOICE,
    Right.RIGHT_TO_OPT_OUT: [OPT_OUT_OF_HAVING_MY_DATA_SOLD_TO_THIRD_, OPT_OUT_OF_HAVING_MY_DATA_SHARED_FOR_CRO, LIMIT_THE_USE_AND_DISCLOSURE_OF_MY_SENSI],
    Right.RIGHT_TO_LIST_OF_THIRD_PARTIES: KNOW_WHAT_INFORMATION_IS_BEING_COLLECTED,
    Right.RIGHT_TO_DELETE: HAVE_MY_INFORMATION_DELETED_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Access my personal information": Right.RIGHT_TO_ACCESS,
    "Know what information is being collected from me": Right.RIGHT_TO_LIST_OF_THIRD_PARTIES,
    "Have my information deleted": Right.RIGHT_TO_DELETE,
    "Opt out of having my data sold to third parties": Right.RIGHT_TO_OPT_OUT,
    "Opt out of having my data shared for cross-context behavioral advertising": Right.RIGHT_TO_OPT_OUT,
    "Limit the use and disclosure of my sensitive personal information": Right.RIGHT_TO_OPT_OUT,
    "Opt in to the sale of my personal data": None,
    "Fix inaccurate information": None,
    "Receive a copy of my personal information": None,
    "Other (please specify in the comment box below)": None,
}
RIGHTS_OPTIONS_CSS = 'label[for="actionAccess"], label:has(> #actionAccess), label[for="actionKnow"], label:has(> #actionKnow), label[for="actionDelete"], label:has(> #actionDelete), label[for="actionOptOut"], label:has(> #actionOptOut), label[for="actionAdvertising"], label:has(> #actionAdvertising), label[for="actionSensitive"], label:has(> #actionSensitive), label[for="actionOptIn"], label:has(> #actionOptIn), label[for="actionFix"], label:has(> #actionFix), label[for="actionCopy"], label:has(> #actionCopy), label[for="actionOther"], label:has(> #actionOther)'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    await SuperScraper.check_boxes(tab, [entry])
    fields = {
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        LAW_RELIED_ON_FIELD: "Other",
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [REQUESTING_FOR_MYSELF_CHECKBOX, ACCURACY_DECLARATION_CHECKBOX, DELETION_IS_IRREVERSIBLE_CHECKBOX, EMAIL_VALIDATION_NOTICE_CHECKBOX, PUBLIC_RECORDS_NOTICE_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Full name": FULL_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Law relied on": LAW_RELIED_ON_FIELD,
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
