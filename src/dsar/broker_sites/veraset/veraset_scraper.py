# veraset.com — Do-not-sell form keyed to a mobile advertising ID.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_LIST_OF_THIRD_PARTIES, RIGHT_TO_DELETE.
# Needs ADVERTISING_ID; without one a live submission is rejected.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #Name                        First name
#   #Last-Name                   Last name
#   #Email                       Email
#   #Advertising-ID              Advertising ID
#   #Right-to-access             Right to access
#   #Right-to-know               Right to know
#   #Deletion                    Deletion
#   #Opt-Out                     Opt Out
#   #Limited-use-of-sensitive-information Limited use of sensitive information
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.veraset.com/legal/do-not-sell-request'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@id="Name"]'
LAST_NAME_FIELD = '//*[@id="Last-Name"]'
EMAIL_FIELD = '//*[@id="Email"]'
ADVERTISING_ID_FIELD = '//*[@id="Advertising-ID"]'
RIGHT_TO_ACCESS_CHOICE = '//*[@id="Right-to-access"]'
RIGHT_TO_KNOW_CHOICE = '//*[@id="Right-to-know"]'
DELETION_CHOICE = '//*[@id="Deletion"]'
OPT_OUT_CHOICE = '//*[@id="Opt-Out"]'
LIMITED_USE_OF_SENSITIVE_INFORMATION_CHO = '//*[@id="Limited-use-of-sensitive-information"]'
SUBMIT_BUTTON = '//form[.//*[@id="Name"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: RIGHT_TO_ACCESS_CHOICE,
    Right.RIGHT_TO_OPT_OUT: [OPT_OUT_CHOICE, LIMITED_USE_OF_SENSITIVE_INFORMATION_CHO],
    Right.RIGHT_TO_LIST_OF_THIRD_PARTIES: RIGHT_TO_KNOW_CHOICE,
    Right.RIGHT_TO_DELETE: DELETION_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Right to access": Right.RIGHT_TO_ACCESS,
    "Right to know": Right.RIGHT_TO_LIST_OF_THIRD_PARTIES,
    "Deletion": Right.RIGHT_TO_DELETE,
    "Opt Out": Right.RIGHT_TO_OPT_OUT,
    "Limited use of sensitive information": Right.RIGHT_TO_OPT_OUT,
}
RIGHTS_OPTIONS_CSS = 'label[for="Right-to-access"], label:has(> #Right-to-access), label[for="Right-to-know"], label:has(> #Right-to-know), label[for="Deletion"], label:has(> #Deletion), label[for="Opt-Out"], label:has(> #Opt-Out), label[for="Limited-use-of-sensitive-information"], label:has(> #Limited-use-of-sensitive-information)'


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
        ADVERTISING_ID_FIELD: SuperScraper.ADVERTISING_ID,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, choices)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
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
