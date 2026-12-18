# idatabasesolutions.com — Personal information request form for all states other than California.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_DELETE.
# The one deletion box also stops any sale, so opting out alone is not sent.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   n=fname                      First name
#   n=lname                      Last name
#   n=email                      Email
#   n=street                     Street address
#   n=city                       City
#   n=state                      State
#   n=postal-code                ZIP code
#   //input[@name="provide-info-about-me[]"] RIGHT_TO_ACCESS choice
#   //input[@name="delete-info-about-me[]"] RIGHT_TO_DELETE choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://idatabasesolutions.com/personal-information-request-all-other-states/'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//*[@name="fname"]'
LAST_NAME_FIELD = '//*[@name="lname"]'
EMAIL_FIELD = '//*[@name="email"]'
STREET_ADDRESS_FIELD = '//*[@name="street"]'
CITY_FIELD = '//*[@name="city"]'
STATE_FIELD = '//*[@name="state"]'
ZIP_CODE_FIELD = '//*[@name="postal-code"]'
RIGHT_TO_ACCESS_CHOICE = '//input[@name="provide-info-about-me[]"]'
RIGHT_TO_DELETE_CHOICE = '//input[@name="delete-info-about-me[]"]'
SUBMIT_BUTTON = '//input[@type="submit" and @value="Submit"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: RIGHT_TO_ACCESS_CHOICE,
    Right.RIGHT_TO_DELETE: RIGHT_TO_DELETE_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE,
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
            "City": CITY_FIELD,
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
