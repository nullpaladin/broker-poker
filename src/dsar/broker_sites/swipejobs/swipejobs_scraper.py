# swipejobs.com — Privacy center request form with custom dropdowns.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #privacy-first-name          First name
#   #privacy-last-name           Last name
#   #privacy-email               Email
#   #privacy-phone               Phone number
#   #privacy-details             Details
#   #privacy-confirmed           Accuracy confirmation
#   //*[@id="privacy-request-type"] Request type
#   #privacy-requestor-type      Who is this request for
#   #privacy-jurisdiction        Where you live
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.swipejobs.com/privacy-center'

FIRST_NAME_FIELD = '//*[@id="privacy-first-name"]'
LAST_NAME_FIELD = '//*[@id="privacy-last-name"]'
EMAIL_FIELD = '//*[@id="privacy-email"]'
PHONE_NUMBER_FIELD = '//*[@id="privacy-phone"]'
DETAILS_FIELD = '//*[@id="privacy-details"]'
ACCURACY_CONFIRMATION_CHECKBOX = '//*[@id="privacy-confirmed"]'
REQUEST_TYPE_DROPDOWN = '//*[@id="privacy-request-type"]'
WHO_IS_THIS_REQUEST_FOR_DROPDOWN = '//*[@id="privacy-requestor-type"]'
WHERE_YOU_LIVE_DROPDOWN = '//*[@id="privacy-jurisdiction"]'
SUBMIT_BUTTON = '//form[.//*[@id="privacy-first-name"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Get a copy of my information, correct it or port it",
    Right.RIGHT_TO_OPT_OUT: "Opt out of the sale or sharing of my information",
    Right.RIGHT_TO_DELETE: "Delete my information",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Get a copy of my information, correct it or port it": Right.RIGHT_TO_ACCESS,
    "Delete my information": Right.RIGHT_TO_DELETE,
    "Opt out of the sale or sharing of my information": Right.RIGHT_TO_OPT_OUT,
    "Remove me from candidate search results": None,
    "Object to how you use my information": None,
    "Something else": None,
}
RIGHTS_OPTIONS_CSS = '[role="option"]'


async def _dismiss_cookie_banner(tab):
    """The banner covers the form, so clicks on the fields under it would land on the banner."""
    button = await tab.find(xpath='//button[starts-with(normalize-space(.), "Reject") or starts-with(normalize-space(.), "Decline") or starts-with(normalize-space(.), "Accept")]', timeout=3, raise_exc=False)
    if button:
        await button.click()
        await asyncio.sleep(1)


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)
    await _dismiss_cookie_banner(tab)

    message = SuperScraper.request_statement([right], broker='Swipejobs')
    option_label = "I am making a request about myself"
    await SuperScraper.choose_dropdown_option_by_xpath(tab, WHO_IS_THIS_REQUEST_FOR_DROPDOWN, f'//*[@role="option"][normalize-space()="{option_label}"]', sleep=1)
    option_label = SuperScraper.STATE
    await SuperScraper.choose_dropdown_option_by_xpath(tab, WHERE_YOU_LIVE_DROPDOWN, f'//*[@role="option"][normalize-space()="{option_label}"]', sleep=1)
    await SuperScraper.click_item_by_xpath(tab, REQUEST_TYPE_DROPDOWN, sleep=1)
    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)
    await SuperScraper.click_item_by_xpath(tab, f'//*[@role="option"][normalize-space()="{entry}"]', sleep=1)
    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        DETAILS_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [ACCURACY_CONFIRMATION_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
        })
    if not await tab.find(xpath=SUBMIT_BUTTON, raise_exc=False):
        print(f"{SuperScraper.OOPS} The submit button was not found.")

    if SuperScraper.DRY_RUN:
        await SuperScraper.screenshot(tab, f"dry_run_{right.value}")
        print(f"DRY RUN: would submit {right.name} for {SuperScraper.EMAIL}")
        return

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
