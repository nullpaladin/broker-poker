from django import forms

from app.profiles.env_mapping import FIELD_LABELS, REQUIRED, RIGHTS
from src.state_privacy_request_factory.state_privacy_data import all_states

STATES = [info.state_title for info in all_states()]


def _char(name):
    return forms.CharField(label=FIELD_LABELS[name], required=name in REQUIRED, max_length=200)


class IdentityForm(forms.Form):
    FIRST_NAME, LAST_NAME = _char("FIRST_NAME"), _char("LAST_NAME")
    DATE_OF_BIRTH = forms.CharField(
        label=FIELD_LABELS["DATE_OF_BIRTH"],
        required=False,
        max_length=10,
        help_text="Optional. Only some brokers ask for it.",
    )


class AddressForm(forms.Form):
    ADDRESS, ADDRESS_LINE_TWO, CITY = _char("ADDRESS"), _char("ADDRESS_LINE_TWO"), _char("CITY")
    STATE = forms.ChoiceField(label="State", choices=[("", "Select…")] + [(state, state) for state in STATES])
    ZIP_CODE = _char("ZIP_CODE")


class ContactForm(forms.Form):
    EMAIL = forms.EmailField(label=FIELD_LABELS["EMAIL"])
    PHONE_NUMBER = _char("PHONE_NUMBER")


class OptionalForm(forms.Form):
    LAST_FOUR_SSN = forms.RegexField(
        r"^\d{4}$",
        label=FIELD_LABELS["LAST_FOUR_SSN"],
        required=False,
        help_text="Optional. Only 4 digits. Used by the few brokers that require it.",
    )
    LINKEDIN_URL, FACEBOOK_URL = _char("LINKEDIN_URL"), _char("FACEBOOK_URL")
    TWITTER_URL, INSTAGRAM_URL = _char("TWITTER_URL"), _char("INSTAGRAM_URL")
    JOB_TITLE, COMPANY_NAME = _char("JOB_TITLE"), _char("COMPANY_NAME")


class RightsForm(forms.Form):
    rights = forms.MultipleChoiceField(
        label="Which rights do you want to exercise?",
        widget=forms.CheckboxSelectMultiple,
        choices=[(key, f"{label} — {description}") for key, _, label, description in RIGHTS],
        error_messages={"required": "Select at least one right to continue."},
        help_text="Select at least one. Deletion is permanent: access requests won't be possible for deleted "
        "information.",
    )


class CaptchaForm(forms.Form):
    captcha_mode = forms.ChoiceField(
        widget=forms.RadioSelect,
        label="CAPTCHAs",
        choices=[
            ("solve", "I'll solve CAPTCHAs in the browser window (sites that need this run first)"),
            ("skip", "Skip every site that needs a human"),
            ("2captcha", "Solve them automatically with my 2Captcha API key"),
        ],
    )
    twocaptcha_api_key = forms.CharField(
        label="2Captcha API key",
        required=False,
        max_length=64,
        strip=True,
        widget=forms.PasswordInput(render_value=True, attrs={"autocomplete": "off"}),
        help_text="Only needed for the 2Captcha option. Stored encrypted on this computer. 2Captcha receives "
        "CAPTCHA images only, never your details.",
    )

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("captcha_mode") == "2captcha" and not cleaned_data.get("twocaptcha_api_key"):
            self.add_error("twocaptcha_api_key", "Enter your 2Captcha API key, or pick another option.")
        return cleaned_data


STEPS = [
    ("identity", "About you", IdentityForm),
    ("address", "Address", AddressForm),
    ("contact", "Contact", ContactForm),
    ("optional", "Optional details", OptionalForm),
    ("rights", "Rights", RightsForm),
    ("captcha", "CAPTCHAs", CaptchaForm),
]
STEP_KEYS = [key for key, _, _ in STEPS]
for _form in (IdentityForm, AddressForm, ContactForm, OptionalForm):
    for _field in _form.base_fields.values():
        _field.widget.attrs.setdefault("autocomplete", "off")
