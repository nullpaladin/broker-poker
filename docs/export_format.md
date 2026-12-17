# Broker Poker export format (schema version 1)

"Export profile" produces `broker_poker_export.zip`. The code is `app/exports/bundle.py`.

## Files in the zip

| Entry | Present when | Content |
|-------|--------------|---------|
| `manifest.json` | always | Plain JSON describing the rest (below) |
| `profile.json` | unencrypted export | The export document (below) |
| `profile.json.enc` | encrypted export | The same document, as a Fernet token |
| `debug_logs/<name>` or `debug_logs/<name>.enc` | developer mode, and the run has logs | `results.json` and one `<slug>.log` per failed site |

## `manifest.json`

```json
{
  "schema_version": 1,
  "encrypted": true,
  "has_run_history": false,
  "has_debug_logs": false,
  "kdf": {"name": "pbkdf2-hmac-sha256", "iterations": 600000, "salt": "<base64, 16 random bytes>"}
}
```

Only `schema_version` and `encrypted` (and `kdf`, when encrypted) are read on import. A `schema_version`
higher than the app knows is refused.

## Encryption

Key = URL-safe base64 of PBKDF2-HMAC-SHA256(password, salt, iterations, 32 bytes). Each `.enc` entry is a
[Fernet](https://cryptography.io/en/latest/fernet/) token made with that key.

## The export document

```json
{
  "profile": {
    "FIRST_NAME": "Test", "LAST_NAME": "Person", "EMAIL": "test@example.com",
    "ADDRESS": "1 Example St", "ADDRESS_LINE_TWO": "", "CITY": "Saint Paul", "STATE": "Minnesota",
    "ZIP_CODE": "55101", "PHONE_NUMBER": "651-555-0100",
    "DATE_OF_BIRTH": "", "LAST_FOUR_SSN": "",
    "LINKEDIN_URL": "", "FACEBOOK_URL": "", "TWITTER_URL": "", "INSTAGRAM_URL": "",
    "JOB_TITLE": "", "COMPANY_NAME": "",
    "ADVERTISING_IDS": ["00000000-0000-0000-0000-000000000000"]
  },
  "settings": {
    "rights": ["access", "opt_out", "list_of_third_parties", "delete"],
    "delete_enabled": true,
    "captcha_mode": "solve"
  },
  "runs": []
}
```

- `profile` is required; missing fields are blank.
- `settings.rights`: any of `access`, `opt_out`, `list_of_third_parties`, `delete`; unknown values are dropped.
  `delete_enabled` is only used when `rights` is empty.
- `settings.captcha_mode`: `solve`, `skip` or `2captcha` (imported as `solve`, since the API key is never exported).
- `runs` is written when exporting run history. Import ignores it.

## Making a test export by hand

Edit the document above, then from the folder holding it:

```bash
echo '{"schema_version": 1, "encrypted": false}' > manifest.json
zip test_export.zip manifest.json profile.json
```

To change an encrypted export, the simplest route is to import it and export it again unencrypted. Unencrypted
files hold personal details in plain text: use made-up data, and never commit them.
