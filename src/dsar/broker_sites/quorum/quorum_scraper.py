# quorum.us — Privacy request form with a request-type dropdown.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   n=contact_email              Email
#   n=state                      State
#   n=details                    Details
#   n=device_id                  Advertising ID
#   n=request_type               Request type
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://app.quorum.live/privacy-request?type=opt_out'

EMAIL_FIELD = '//*[@name="contact_email"]'
STATE_FIELD = '//*[@name="state"]'
DETAILS_FIELD = '//*[@name="details"]'
ADVERTISING_ID_FIELD = '//*[@name="device_id"]'
REQUEST_TYPE_DROPDOWN = '//*[@name="request_type"]'
SUBMIT_BUTTON = '//form[.//*[@name="contact_email"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: "Know / access the personal information you hold about me",
    Right.RIGHT_TO_OPT_OUT: ["Opt out of the sale or sharing of my personal information", "Limit use of my sensitive personal information", "Opt out of automated decision-making (ADMT)"],
    Right.RIGHT_TO_DELETE: "Delete my personal information",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    "Select…": None,
    "Know / access the personal information you hold about me": Right.RIGHT_TO_ACCESS,
    "Delete my personal information": Right.RIGHT_TO_DELETE,
    "Correct my personal information": None,
    "Opt out of the sale or sharing of my personal information": Right.RIGHT_TO_OPT_OUT,
    "Limit use of my sensitive personal information": Right.RIGHT_TO_OPT_OUT,
    "Opt out of automated decision-making (ADMT)": Right.RIGHT_TO_OPT_OUT,
    "Other": None,
}
RIGHTS_OPTIONS_CSS = '[name="request_type"] option'


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    message = SuperScraper.request_statement([right], broker='Quorum')
    await SuperScraper.fill_fields(tab, {REQUEST_TYPE_DROPDOWN: entry})
    fields = {
        EMAIL_FIELD: SuperScraper.EMAIL,
        STATE_FIELD: SuperScraper.STATE,
        DETAILS_FIELD: message,
        ADVERTISING_ID_FIELD: SuperScraper.ADVERTISING_ID,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Email": EMAIL_FIELD,
            "State": STATE_FIELD,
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
