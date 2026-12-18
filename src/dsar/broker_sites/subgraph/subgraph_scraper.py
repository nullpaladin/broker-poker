# subgraph.tech — Privacy choices form with one checkbox per right.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   //form//input[@type="email"] Email
#   //form//input[@type="text"]  Full name
#   //form//textarea             Other details
#   //label[contains(normalize-space(.), "what you have about me RIGHT_TO_ACCESS choice
#   //label[contains(normalize-space(.), "Delete my personal inf RIGHT_TO_DELETE choice
#   //label[contains(normalize-space(.), "Do not sell or share") RIGHT_TO_OPT_OUT choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://subgraph.tech/privacy-choices'

EMAIL_FIELD = '//form//input[@type="email"]'
FULL_NAME_FIELD = '//form//input[@type="text"]'
OTHER_DETAILS_FIELD = '//form//textarea'
RIGHT_TO_ACCESS_CHOICE = '//label[contains(normalize-space(.), "what you have about me")]//input'
RIGHT_TO_DELETE_CHOICE = '//label[contains(normalize-space(.), "Delete my personal information")]//input'
RIGHT_TO_OPT_OUT_CHOICE = '//label[contains(normalize-space(.), "Do not sell or share")]//input'
SUBMIT_BUTTON = '//button[normalize-space()="Submit request"]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: RIGHT_TO_ACCESS_CHOICE,
    Right.RIGHT_TO_OPT_OUT: RIGHT_TO_OPT_OUT_CHOICE,
    Right.RIGHT_TO_DELETE: RIGHT_TO_DELETE_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    message = SuperScraper.request_statement(rights, broker='Subgraph')
    fields = {
        EMAIL_FIELD: SuperScraper.EMAIL,
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
        OTHER_DETAILS_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)
    choices = [xpath for right in rights for xpath in (RIGHT_MAP[right] if isinstance(RIGHT_MAP[right], list) else [RIGHT_MAP[right]])]
    await SuperScraper.check_boxes(tab, choices)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Email": EMAIL_FIELD,
            "Full name": FULL_NAME_FIELD,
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
