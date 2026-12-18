# flashlabs.ai — Complianz opt-out preferences form.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #cmplz_datarequest_name      Full name
#   #cmplz_datarequest_email     Email
#   #cmplz_datarequest_request_for_access Request for access
#   #cmplz_datarequest_right_to_data_portability Right to Data Portability
#   #cmplz_datarequest_right_to_be_forgotten Right to be Forgotten
#   #cmplz_datarequest_global_optout Global opt-out from selling and sharing my personal informat
#   #cmplz_datarequest_cross_context Do not sell my personal information for cross-context behavi
#   #cmplz_datarequest_limit_sensitive Limit the use of my sensitive personal information
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.flashlabs.ai/opt-out-preferences'
CAPTCHA_TYPE = 'widget'

FULL_NAME_FIELD = '//*[@id="cmplz_datarequest_name"]'
EMAIL_FIELD = '//*[@id="cmplz_datarequest_email"]'
REQUEST_FOR_ACCESS_CHOICE = '//*[@id="cmplz_datarequest_request_for_access"]'
RIGHT_TO_DATA_PORTABILITY_CHOICE = '//*[@id="cmplz_datarequest_right_to_data_portability"]'
RIGHT_TO_BE_FORGOTTEN_CHOICE = '//*[@id="cmplz_datarequest_right_to_be_forgotten"]'
GLOBAL_OPT_OUT_FROM_SELLING_AND_SHARING_ = '//*[@id="cmplz_datarequest_global_optout"]'
DO_NOT_SELL_MY_PERSONAL_INFORMATION_FOR_ = '//*[@id="cmplz_datarequest_cross_context"]'
LIMIT_THE_USE_OF_MY_SENSITIVE_PERSONAL_I = '//*[@id="cmplz_datarequest_limit_sensitive"]'
SUBMIT_BUTTON = '//*[@id="cmplz-datarequest-submit"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: [REQUEST_FOR_ACCESS_CHOICE, RIGHT_TO_DATA_PORTABILITY_CHOICE],
    Right.RIGHT_TO_OPT_OUT: [GLOBAL_OPT_OUT_FROM_SELLING_AND_SHARING_, DO_NOT_SELL_MY_PERSONAL_INFORMATION_FOR_, LIMIT_THE_USE_OF_MY_SENSITIVE_PERSONAL_I],
    Right.RIGHT_TO_DELETE: RIGHT_TO_BE_FORGOTTEN_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Request for access": Right.RIGHT_TO_ACCESS,
    "Right to Data Portability": Right.RIGHT_TO_ACCESS,
    "Right to be Forgotten": Right.RIGHT_TO_DELETE,
    "Global opt-out from selling and sharing my personal information and limiting the use or disclosure of sensitive personal information.": Right.RIGHT_TO_OPT_OUT,
    "Do not sell my personal information for cross-context behavioral advertising": Right.RIGHT_TO_OPT_OUT,
    "Limit the use of my sensitive personal information": Right.RIGHT_TO_OPT_OUT,
}
RIGHTS_OPTIONS_CSS = 'label[for="cmplz_datarequest_request_for_access"], label:has(> #cmplz_datarequest_request_for_access), label[for="cmplz_datarequest_right_to_data_portability"], label:has(> #cmplz_datarequest_right_to_data_portability), label[for="cmplz_datarequest_right_to_be_forgotten"], label:has(> #cmplz_datarequest_right_to_be_forgotten), label[for="cmplz_datarequest_global_optout"], label:has(> #cmplz_datarequest_global_optout), label[for="cmplz_datarequest_cross_context"], label:has(> #cmplz_datarequest_cross_context), label[for="cmplz_datarequest_limit_sensitive"], label:has(> #cmplz_datarequest_limit_sensitive)'


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    fields = {
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
        EMAIL_FIELD: SuperScraper.EMAIL,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, choices)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Full name": FULL_NAME_FIELD,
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
