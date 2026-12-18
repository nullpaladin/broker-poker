# peoplesearchpro.com — Do-not-sell (record removal) form.
# Rights the form exposes: RIGHT_TO_OPT_OUT.
# The form has no request-type chooser, so it is sent once whichever of these was asked for.
# The site confirms the request by email.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   //label[starts-with(normalize-space(.), "First Name")]/follo First name
#   //label[starts-with(normalize-space(.), "Last Name")]/follow Last name
#   //label[starts-with(normalize-space(.), "Email *")]/followin Email
#   //label[starts-with(normalize-space(.), "Email Verify")]/fol Email verification
#   //label[starts-with(normalize-space(.), "City")]/following:: City
#   //label[starts-with(normalize-space(.), "State")]/following: State
#   (//form//button[@role="checkbox"])[1] Attestation 1
#   (//form//button[@role="checkbox"])[2] Attestation 2
#   (//form//button[@role="checkbox"])[3] Attestation 3
#   (//form//button[@role="checkbox"])[4] Attestation 4
#   submit                       Submit button
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://peoplesearchpro.com/about/contact/do-not-sell'

FIRST_NAME_FIELD = '//label[starts-with(normalize-space(.), "First Name")]/following::input[1]'
LAST_NAME_FIELD = '//label[starts-with(normalize-space(.), "Last Name")]/following::input[1]'
EMAIL_FIELD = '//label[starts-with(normalize-space(.), "Email *")]/following::input[1]'
EMAIL_VERIFICATION_FIELD = '//label[starts-with(normalize-space(.), "Email Verify")]/following::input[1]'
CITY_FIELD = '//label[starts-with(normalize-space(.), "City")]/following::input[1]'
STATE_FIELD = '//label[starts-with(normalize-space(.), "State")]/following::input[1]'
ATTESTATION_CHECKBOX = '(//form//button[@role="checkbox"])[1]'
ATTESTATION_CHECKBOX_AGAIN = '(//form//button[@role="checkbox"])[2]'
ATTESTATION_CHECKBOX_AGAIN_AGAIN = '(//form//button[@role="checkbox"])[3]'
ATTESTATION_CHECKBOX_AGAIN_AGAIN_AGAIN = '(//form//button[@role="checkbox"])[4]'
SUBMIT_BUTTON = '//form[.//label[starts-with(normalize-space(.), "First Name")]/following::input[1]]//*[@type="submit" or (self::button and not(@type="button"))]'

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
        EMAIL_VERIFICATION_FIELD: SuperScraper.EMAIL,
        CITY_FIELD: SuperScraper.CITY,
        STATE_FIELD: SuperScraper.STATE,
    }
    await SuperScraper.fill_fields(tab, fields)
    await SuperScraper.check_boxes(tab, [ATTESTATION_CHECKBOX, ATTESTATION_CHECKBOX_AGAIN, ATTESTATION_CHECKBOX_AGAIN_AGAIN, ATTESTATION_CHECKBOX_AGAIN_AGAIN_AGAIN])

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {
            "First name": FIRST_NAME_FIELD,
            "Last name": LAST_NAME_FIELD,
            "Email": EMAIL_FIELD,
            "Email verification": EMAIL_VERIFICATION_FIELD,
            "City": CITY_FIELD,
            "State": STATE_FIELD,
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
