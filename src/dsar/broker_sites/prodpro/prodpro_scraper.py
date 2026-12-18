# prodpro.com — Privacy policy opt-out form.
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   //input[contains(@class, "field-first-name")] First name
#   //input[contains(@class, "field-last-name")] Last name
#   #fieldPErydoOjOn             Email
#   #fieldblNe81Orxw             Phone number
#   #fieldb1rA8JDjKk             Street address
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://app.prodpro.com/privacy-policy-opt-out-form'

FIRST_NAME_FIELD = '//input[contains(@class, "field-first-name")]'
LAST_NAME_FIELD = '//input[contains(@class, "field-last-name")]'
EMAIL_FIELD = '//*[@id="fieldPErydoOjOn"]'
PHONE_NUMBER_FIELD = '//*[@id="fieldblNe81Orxw"]'
STREET_ADDRESS_FIELD = '//*[@id="fieldb1rA8JDjKk"]'
SUBMIT_BUTTON = '//button[contains(@class, "af-form-submit") and not(contains(@class, "ng-hide"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_OPT_OUT: "this form",
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, rights):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    fields = {
        FIRST_NAME_FIELD: SuperScraper.FIRST_NAME,
        LAST_NAME_FIELD: SuperScraper.LAST_NAME,
        EMAIL_FIELD: SuperScraper.EMAIL,
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
    }
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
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
