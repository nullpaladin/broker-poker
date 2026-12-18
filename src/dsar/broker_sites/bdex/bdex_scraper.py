# bdex.com — Data sharing opt-out form; an email address and two checkboxes.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #forminator-field-email-1_6b241f6f9fad6 Email
#   #forminator-field-checkbox-1-1-6b241f6f9fad6 Opt out of sharing my information on the BDEX platform
#   #forminator-field-checkbox-1-2-6b241f6f9fad6 Show me what information you have on file about me
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.bdex.com/privacy-policy/data-sharing-opt-out/'
CAPTCHA_TYPE = 'widget'

EMAIL_FIELD = '//*[@id="forminator-field-email-1_6b241f6f9fad6"]'
OPT_OUT_OF_SHARING_MY_INFORMATION_ON_THE = '//*[@id="forminator-field-checkbox-1-1-6b241f6f9fad6"]'
SHOW_ME_WHAT_INFORMATION_YOU_HAVE_ON_FIL = '//*[@id="forminator-field-checkbox-1-2-6b241f6f9fad6"]'
SUBMIT_BUTTON = '//form[.//*[@id="forminator-field-email-1_6b241f6f9fad6"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: SHOW_ME_WHAT_INFORMATION_YOU_HAVE_ON_FIL,
    Right.RIGHT_TO_OPT_OUT: OPT_OUT_OF_SHARING_MY_INFORMATION_ON_THE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Opt out of sharing my information on the BDEX platform": Right.RIGHT_TO_OPT_OUT,
    "Show me what information you have on file about me": Right.RIGHT_TO_ACCESS,
}
RIGHTS_OPTIONS_CSS = 'label[for="forminator-field-checkbox-1-1-6b241f6f9fad6"], label:has(> #forminator-field-checkbox-1-1-6b241f6f9fad6), label[for="forminator-field-checkbox-1-2-6b241f6f9fad6"], label:has(> #forminator-field-checkbox-1-2-6b241f6f9fad6)'


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    fields = {
        EMAIL_FIELD: SuperScraper.EMAIL,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, choices)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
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
