# propensity.com — "Your privacy choices" form; an email address and one checkbox per right.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #Email                       Email
#   #Access-my-Personal-Information To access my personal information.
#   #Delete-my-Personal-Information To delete my personal information.
#   #Opt-Out-of-the-Sales-or-Share-of-my-Personal-Information To opt out of the ‘sale’ or ‘share’ of my personal informati
#   #Limit-the-use-and-Disclose-of-my-Sensitive-Personal-Informa To limit the use and disclosure of my sensitive personal inf
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.propensity.com/your-privacy-choices'

EMAIL_FIELD = '//*[@id="Email"]'
TO_ACCESS_MY_PERSONAL_INFORMATION_CHOICE = '//*[@id="Access-my-Personal-Information"]'
TO_DELETE_MY_PERSONAL_INFORMATION_CHOICE = '//*[@id="Delete-my-Personal-Information"]'
TO_OPT_OUT_OF_THE_SALE_OR_SHARE_OF_MY_PE = '//*[@id="Opt-Out-of-the-Sales-or-Share-of-my-Personal-Information"]'
TO_LIMIT_THE_USE_AND_DISCLOSURE_OF_MY_SE = '//*[@id="Limit-the-use-and-Disclose-of-my-Sensitive-Personal-Information"]'
SUBMIT_BUTTON = '//form[.//*[@id="Email"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: TO_ACCESS_MY_PERSONAL_INFORMATION_CHOICE,
    Right.RIGHT_TO_OPT_OUT: [TO_OPT_OUT_OF_THE_SALE_OR_SHARE_OF_MY_PE, TO_LIMIT_THE_USE_AND_DISCLOSURE_OF_MY_SE],
    Right.RIGHT_TO_DELETE: TO_DELETE_MY_PERSONAL_INFORMATION_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "To access my personal information.": Right.RIGHT_TO_ACCESS,
    "To delete my personal information.": Right.RIGHT_TO_DELETE,
    "To opt out of the ‘sale’ or ‘share’ of my personal information.": Right.RIGHT_TO_OPT_OUT,
    "To limit the use and disclosure of my sensitive personal information.": Right.RIGHT_TO_OPT_OUT,
}
RIGHTS_OPTIONS_CSS = 'label[for="Access-my-Personal-Information"], label:has(> #Access-my-Personal-Information), label[for="Delete-my-Personal-Information"], label:has(> #Delete-my-Personal-Information), label[for="Opt-Out-of-the-Sales-or-Share-of-my-Personal-Information"], label:has(> #Opt-Out-of-the-Sales-or-Share-of-my-Personal-Information), label[for="Limit-the-use-and-Disclose-of-my-Sensitive-Personal-Information"], label:has(> #Limit-the-use-and-Disclose-of-my-Sensitive-Personal-Information)'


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
