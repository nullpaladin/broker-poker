import json

from cryptography.fernet import Fernet
from django.db import models

from app import paths

CAPTCHA_MODES = [("solve", "Solve CAPTCHAs in the browser window"), ("skip", "Skip sites that need a human"),
                 ("2captcha", "Solve with my 2Captcha API key")]
DEFAULT_RIGHTS = ["access", "opt_out", "list_of_third_parties"]


def _fernet() -> Fernet:
    return Fernet(paths.fernet_key())


class Profile(models.Model):
    """Single local profile. PII lives in an encrypted blob; only the state is plaintext
    (needed for rights gating and harmless on its own)."""
    encrypted_pii = models.BinaryField(default=b"")
    state = models.CharField(max_length=40, blank=True)
    delete_enabled = models.BooleanField(default=False)
    rights = models.JSONField(default=list)
    encrypted_twocaptcha_key = models.BinaryField(default=b"")
    captcha_mode = models.CharField(max_length=10, choices=CAPTCHA_MODES, default="solve")
    complete = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def data(self) -> dict:
        if not self.encrypted_pii:
            return {}
        return json.loads(_fernet().decrypt(bytes(self.encrypted_pii)))

    @data.setter
    def data(self, value: dict):
        self.encrypted_pii = _fernet().encrypt(json.dumps(value).encode())
        self.state = value.get("STATE", "")

    def active_rights(self) -> list:
        """Chosen rights; profiles saved before the rights step existed fall back to the old defaults."""
        return list(self.rights) or DEFAULT_RIGHTS + (["delete"] if self.delete_enabled else [])

    @property
    def twocaptcha_key(self) -> str:
        if not self.encrypted_twocaptcha_key:
            return ""
        return _fernet().decrypt(bytes(self.encrypted_twocaptcha_key)).decode()

    @twocaptcha_key.setter
    def twocaptcha_key(self, value: str):
        self.encrypted_twocaptcha_key = _fernet().encrypt(value.encode()) if value else b""

    @classmethod
    def current(cls) -> "Profile":
        return cls.objects.first() or cls.objects.create()
