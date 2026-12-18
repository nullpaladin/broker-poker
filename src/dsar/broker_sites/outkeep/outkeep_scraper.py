# outkeep.com — Opt-out or delete form. The "website" field is a honeypot and stays empty.
# Rights the form exposes: RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #fullName                    Full name
#   //*[@id="emails.0.value"]    Email
#   #confirmationEmail           Confirmation email
#   #notes                       Notes
#   //div[button[@role="checkbox"] and contains(., "Delete my in RIGHT_TO_DELETE choice
#   //div[button[@role="checkbox"] and contains(., "Do not sell  RIGHT_TO_OPT_OUT choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://app.outkeep.com/dont-sell-my-info'

FULL_NAME_FIELD = '//*[@id="fullName"]'
EMAIL_FIELD = '//*[@id="emails.0.value"]'
CONFIRMATION_EMAIL_FIELD = '//*[@id="confirmationEmail"]'
NOTES_FIELD = '//*[@id="notes"]'
RIGHT_TO_DELETE_CHOICE = '//div[button[@role="checkbox"] and contains(., "Delete my information")]/button'
RIGHT_TO_OPT_OUT_CHOICE = '//div[button[@role="checkbox"] and contains(., "Do not sell or share my information")]/button'
SUBMIT_BUTTON = '//form[.//*[@id="fullName"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: RIGHT_TO_OPT_OUT_CHOICE,
    Right.RIGHT_TO_DELETE: RIGHT_TO_DELETE_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    message = SuperScraper.request_statement(rights, broker='Outkeep')
    fields = {
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
        EMAIL_FIELD: SuperScraper.EMAIL,
        CONFIRMATION_EMAIL_FIELD: SuperScraper.EMAIL,
        NOTES_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, choices)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Full name": FULL_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Confirmation email": CONFIRMATION_EMAIL_FIELD,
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
