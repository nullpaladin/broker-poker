# atxteaparty.com — Privacy request form with one radio button per request.
# Rights the form exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #email                       Email
#   #name                        Full name
#   #phone                       Phone number
#   #address                     Street address
#   #detail                      Detail
#   //input[@name="role"][@value="self"] My own data
#   n=attest                     Attestation
#   //input[@name="kind"][@value="access"] RIGHT_TO_ACCESS choice
#   //input[@name="kind"][@value="delete"] RIGHT_TO_DELETE choice
#   //input[@name="kind"][@value="opt_out_sale"] RIGHT_TO_OPT_OUT choice
#   //input[@name="kind"][@value="opt_out_ads"] RIGHT_TO_OPT_OUT choice
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://atxteaparty.com/privacy-request'

EMAIL_FIELD = '//*[@id="email"]'
FULL_NAME_FIELD = '//*[@id="name"]'
PHONE_NUMBER_FIELD = '//*[@id="phone"]'
STREET_ADDRESS_FIELD = '//*[@id="address"]'
DETAIL_FIELD = '//*[@id="detail"]'
MY_OWN_DATA_CHECKBOX = '//input[@name="role"][@value="self"]'
ATTESTATION_CHECKBOX = '//*[@name="attest"]'
RIGHT_TO_ACCESS_CHOICE = '//input[@name="kind"][@value="access"]'
RIGHT_TO_DELETE_CHOICE = '//input[@name="kind"][@value="delete"]'
RIGHT_TO_OPT_OUT_CHOICE = '//input[@name="kind"][@value="opt_out_sale"]'
RIGHT_TO_OPT_OUT_CHOICE_AGAIN = '//input[@name="kind"][@value="opt_out_ads"]'
SUBMIT_BUTTON = '//form[.//*[@id="email"]]//*[@type="submit" or (self::button and not(@type="button"))]'

RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: RIGHT_TO_ACCESS_CHOICE,
    Right.RIGHT_TO_OPT_OUT: [RIGHT_TO_OPT_OUT_CHOICE, RIGHT_TO_OPT_OUT_CHOICE_AGAIN],
    Right.RIGHT_TO_DELETE: RIGHT_TO_DELETE_CHOICE,
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    message = SuperScraper.request_statement([right], broker='ATX Tea Party')
    await SuperScraper.check_boxes(tab, [entry])
    fields = {
        EMAIL_FIELD: SuperScraper.EMAIL,
        FULL_NAME_FIELD: f"{SuperScraper.FIRST_NAME} {SuperScraper.LAST_NAME}",
        PHONE_NUMBER_FIELD: SuperScraper.PHONE_NUMBER,
        STREET_ADDRESS_FIELD: SuperScraper.ADDRESS,
        DETAIL_FIELD: message,
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [MY_OWN_DATA_CHECKBOX, ATTESTATION_CHECKBOX])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "Email": EMAIL_FIELD,
            "Full name": FULL_NAME_FIELD,
            "Street address": STREET_ADDRESS_FIELD,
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
