import pytest


@pytest.fixture(autouse=True)
def isolated_data_dir(tmp_path_factory, monkeypatch):
    monkeypatch.setenv("BROKER_POKER_DATA_DIR", str(tmp_path_factory.mktemp("broker_poker_data")))


@pytest.fixture(autouse=True)
def fake_chromium(monkeypatch):
    import sys

    monkeypatch.setenv("CHROMIUM_LOCATION", sys.executable)
    monkeypatch.setenv("DISPLAY", ":99")  # headed-run preflight; the tests never open a real browser


@pytest.fixture(autouse=True)
def isolated_debug_logs(tmp_path_factory, monkeypatch):
    monkeypatch.setenv("BROKER_POKER_DEBUG_LOGS_DIR", str(tmp_path_factory.mktemp("debug_logs")))
