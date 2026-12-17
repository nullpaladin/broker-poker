import pytest

from app.emails import helper
from app.exports import bundle

PAYLOAD = {"profile": {"EMAIL": "a@b.c"}, "settings": {"delete_enabled": False}}


def test_roundtrip_encrypted():
    blob = bundle.export_bundle(PAYLOAD, "pw")
    assert b"a@b.c" not in blob and bundle.needs_password(blob)
    assert bundle.import_bundle(blob, "pw") == PAYLOAD


def test_wrong_password_and_missing():
    blob = bundle.export_bundle(PAYLOAD, "pw")
    with pytest.raises(bundle.BundleError, match="Wrong password"):
        bundle.import_bundle(blob, "nope")
    with pytest.raises(bundle.BundleError, match="required"):
        bundle.import_bundle(blob)


def test_plaintext_and_history():
    blob = bundle.export_bundle(PAYLOAD, None, runs=[{"id": 1}])
    imported = bundle.import_bundle(blob)
    assert imported["runs"] == [{"id": 1}] and imported["profile"]["EMAIL"] == "a@b.c"


def test_newer_schema_refused(monkeypatch):
    blob = bundle.export_bundle(PAYLOAD, None)
    monkeypatch.setattr(bundle, "SCHEMA_VERSION", 0)
    with pytest.raises(bundle.BundleError, match="newer"):
        bundle.import_bundle(blob)


def test_garbage():
    with pytest.raises(bundle.BundleError):
        bundle.import_bundle(b"not a zip")


def test_email_batches_and_body():
    batches = helper.batches()
    assert sum(map(len, batches)) == len(helper.recipients()) and all(len(batch) <= 50 for batch in batches)


def test_email_is_written_for_the_users_state_and_rights():
    profile = {
        "FIRST_NAME": "Jo",
        "LAST_NAME": "Doe",
        "EMAIL": "a@b.c",
        "STATE": "Minnesota",
        "ADVERTISING_IDS": ["one", "two"],
    }
    body = helper.body(profile, ["access", "list_of_third_parties", "delete"])
    assert "Minnesota Consumer Data Privacy Act" in body and "325M.14(d)" in body
    assert "Email: a@b.c" in body and "Mobile Advertising IDs: one, two" in body and body.endswith("Jo Doe\n")
    assert "delete data LAST" in body and body.index("third parties") < body.index("Delete my personal data")
    assert "Opt me out" not in body
    assert "Delete my personal data" not in helper.body(profile, ["access"])
    assert "LAST" not in helper.body(profile, ["access"])

    iowa = helper.body({**profile, "STATE": "Iowa"}, ["access", "list_of_third_parties"])
    assert "Iowa Consumer Data Protection Act" in iowa and "325M" not in iowa
    assert "third parties" not in iowa  # Iowa does not grant that right
    assert helper.subject({"STATE": "Iowa"}) == "Iowa Consumer Data Protection Act Request"

    no_law = helper.body({**profile, "STATE": "Ohio"}, ["access", "delete"])
    assert "Act" not in no_law and "Delete my personal data" in no_law
    assert helper.subject({"STATE": "Ohio"}) == "Personal Data Privacy Request"


def test_export_includes_debug_logs_encrypted():
    import io
    import zipfile

    blob = bundle.export_bundle(PAYLOAD, "pw123456", None, debug_logs={"results.json": b'{"a": "failed"}'})
    names = zipfile.ZipFile(io.BytesIO(blob)).namelist()
    assert "debug_logs/results.json.enc" in names and b'"failed"' not in blob
    plain = bundle.export_bundle(PAYLOAD, None, None, debug_logs={"a.log": b"err"})
    assert "debug_logs/a.log" in zipfile.ZipFile(io.BytesIO(plain)).namelist()
    assert bundle.import_bundle(blob, "pw123456")["profile"]["EMAIL"] == "a@b.c"
