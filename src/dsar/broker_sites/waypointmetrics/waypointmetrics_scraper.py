# waypointmetrics.com — Squarespace privacy choices form.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   //input[contains(@id, "-fname-field")] First name
#   //input[contains(@id, "-lname-field")] Last name
#   //input[@type="email"]       Email
#   #text-029f3cda-676d-4a9d-a0c4-e5908e0fc917-field State
#   //input[@value="Know or access my personal information"] RIGHT_TO_ACCESS choice
#   //input[@value="Delete my personal information"] RIGHT_TO_DELETE choice
#   //input[starts-with(@value, "Opt out of sale")] RIGHT_TO_OPT_OUT choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.waypointmetrics.com/opt-out'
CAPTCHA_TYPE = 'widget'

FIRST_NAME_FIELD = '//input[contains(@id, "-fname-field")]'
LAST_NAME_FIELD = '//input[contains(@id, "-lname-field")]'
EMAIL_FIELD = '//input[@type="email"]'
STATE_FIELD = '//*[@id="text-029f3cda-676d-4a9d-a0c4-e5908e0fc917-field"]'
RIGHT_TO_ACCESS_CHOICE = '//input[@value="Know or access my personal information"]'
RIGHT_TO_DELETE_CHOICE = '//input[@value="Delete my personal information"]'
RIGHT_TO_OPT_OUT_CHOICE = '//input[starts-with(@value, "Opt out of sale")]'
SUBMIT_BUTTON = '//form[.//input[contains(@id, "-fname-field")]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: RIGHT_TO_ACCESS_CHOICE,
    Right.RIGHT_TO_OPT_OUT: RIGHT_TO_OPT_OUT_CHOICE,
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
        STATE_FIELD: SuperScraper.STATE,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, choices)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "State": STATE_FIELD,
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
