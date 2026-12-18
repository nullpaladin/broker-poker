# tracerfy.com — "Your privacy choices" page with two separate forms.
# Rights the page exposes: RIGHT_TO_ACCESS, RIGHT_TO_OPT_OUT, RIGHT_TO_DELETE.
# The opt-out has its own short form; access and deletion share the request form.
# A CAPTCHA guards submission: a live run pauses for a manual solve.
# Built from the live form; no real submission has been made, so no confirmation text is checked.
#
# Page elements:
#   #id_optout-*                 Opt-out form: name, address, city, state, ZIP, phone, email
#   #id_request-request_type     Request form: "Type of Request" dropdown
#   #id_request-requester_role   Request form: "I am" dropdown
#   #id_request-*                Request form: name, address, contact, state of residence, details
#   submit                       "Submit Opt-Out Request" / "Submit Request" buttons
import asyncio

from pydoll.browser.chromium import Chrome

from src.dsar.rights import Right
from src.dsar.super_scraper import SuperScraper

URL = 'https://www.tracerfy.com/privacy-choices'
CAPTCHA_TYPE = 'widget'

OPT_OUT_FORM = 'id_optout'
REQUEST_FORM = 'id_request'
REQUEST_TYPE_DROPDOWN = '//*[@id="id_request-request_type"]'
REQUESTER_ROLE_DROPDOWN = '//*[@id="id_request-requester_role"]'
STATE_OF_RESIDENCE_DROPDOWN = '//*[@id="id_request-state_of_residence"]'
DETAILS_FIELD = '//*[@id="id_request-details"]'
OPT_OUT_BUTTON = '//button[normalize-space()="Submit Opt-Out Request"]'
REQUEST_BUTTON = '//button[normalize-space()="Submit Request"]'

# The opt-out entry is the short form itself; the others are options of the request dropdown.
OPT_OUT_ENTRY = 'opt-out form'
RIGHT_MAP = {
    Right.RIGHT_TO_ACCESS: 'Access — get a copy of the information we hold about me',
    Right.RIGHT_TO_OPT_OUT: OPT_OUT_ENTRY,
    Right.RIGHT_TO_DELETE: 'Deletion — delete the information we hold about me',
}
RIGHTS_SUPPORTED = tuple(RIGHT_MAP)

PAGE_RIGHTS = {
    'Access — get a copy of the information we hold about me': Right.RIGHT_TO_ACCESS,
    'Deletion — delete the information we hold about me': Right.RIGHT_TO_DELETE,
    'Correction — fix information that is inaccurate': None,
    'Appeal — appeal our decision on an earlier request': None,
    'Select a request type': None,
}
RIGHTS_OPTIONS_CSS = '#id_request-request_type option'


def _identity_fields(form):
    """The two forms repeat the same identity fields under different id prefixes."""
    values = {
        'first_name': SuperScraper.FIRST_NAME,
        'last_name': SuperScraper.LAST_NAME,
        'address': SuperScraper.ADDRESS,
        'city': SuperScraper.CITY,
        'state': SuperScraper.STATE,
        'zip_code': SuperScraper.ZIP_CODE,
        'phone': SuperScraper.PHONE_NUMBER,
        'email': SuperScraper.EMAIL,
    }
    return {f'//*[@id="{form}-{name}"]': value for name, value in values.items()}


async def submit_request(tab, right, entry):
    await tab.go_to(URL)
    await asyncio.sleep(6)

    if SuperScraper.HEALTH_CHECK:
        offered = await SuperScraper.read_option_labels(tab, RIGHTS_OPTIONS_CSS)
        SuperScraper.audit_rights(offered, PAGE_RIGHTS)

    if entry == OPT_OUT_ENTRY:
        fields = _identity_fields(OPT_OUT_FORM)
        button = OPT_OUT_BUTTON
    else:
        fields = _identity_fields(REQUEST_FORM)
        fields[REQUEST_TYPE_DROPDOWN] = entry
        fields[REQUESTER_ROLE_DROPDOWN] = 'The person whose information this is'
        fields[STATE_OF_RESIDENCE_DROPDOWN] = SuperScraper.STATE
        fields[DETAILS_FIELD] = SuperScraper.request_statement([right], broker='Tracerfy')
        button = REQUEST_BUTTON
    await SuperScraper.fill_fields(tab, fields)

    if SuperScraper.HEALTH_CHECK:
        await SuperScraper.assert_fields_filled(tab, {xpath: xpath for xpath, value in fields.items() if value})
    if not await tab.find(xpath=button, raise_exc=False):
        print(f"{SuperScraper.OOPS} The submit button was not found.")

    if SuperScraper.DRY_RUN:
        await SuperScraper.screenshot(tab, f"dry_run_{right.value}")
        print(f"DRY RUN: would submit {right.name} for {SuperScraper.EMAIL}")
        return

    input("Solve the CAPTCHA in the browser window, then press Enter to submit... ")
    await SuperScraper.click_item_by_xpath(tab, button, sleep=1)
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
            await submit_request(tab, right, RIGHT_MAP[right])


asyncio.run(main())
