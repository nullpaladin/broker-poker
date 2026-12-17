"""livecapture against a real headless Chromium and a local data: page (no network). Skipped without Chromium."""

import json
import os
import shutil
import signal
import subprocess
import time
import urllib.request

import pytest

from app.runs import livecapture

CHROMIUM = next(
    (
        process
        for process in (shutil.which("chromium"), shutil.which("chromium-browser"), "/snap/bin/chromium")
        if process and os.path.exists(process)
    ),
    None,
)
PAGE = (
    "data:text/html,<body style='margin:0'><div style='height:1500px'>top</div>"
    "<img id='captchaimg' width=120 height=40 style='display:block;background:red'>"
    "<input id='captchaCode' style='width:120px;display:block'></body>"
)


@pytest.fixture
def browser(tmp_path):
    if not CHROMIUM:
        pytest.skip("no real Chromium installed")
    port = livecapture.free_port()
    proc = subprocess.Popen(
        [
            CHROMIUM,
            "--headless=new",
            "--no-sandbox",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={tmp_path}",
            "--window-size=800,600",
            PAGE,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        for _ in range(100):
            try:
                if any(
                    started.get("type") == "page" and "captchaimg" in started.get("url", "")
                    for started in json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=1))
                ):
                    break
            except OSError:
                pass
            time.sleep(0.2)
        for _ in range(100):  # the page URL shows up before the page has loaded: wait until it is laid out
            try:
                if _eval(
                    port, "document.readyState === 'complete' && document.getElementById('captchaimg').offsetHeight > 0"
                ):
                    break
            except (OSError, livecapture.LiveViewError):
                pass
            time.sleep(0.2)
        yield port
    finally:
        try:
            os.killpg(proc.pid, signal.SIGKILL)  # the whole group: killing only the main process leaves helpers running
        except ProcessLookupError:
            pass
        proc.wait()


def _eval(port, script):
    connection = livecapture.DevToolsConnection(port)
    try:
        return connection.call("Runtime.evaluate", expression=script, returnByValue=True)["result"].get("value")
    finally:
        connection.close()


def test_snapshot_clips_and_scrolls_to_captcha(browser):
    snap = livecapture.snapshot(browser)
    assert snap["found"] and snap["image"]
    assert 100 <= snap["w"] <= 200 and 40 <= snap["h"] <= 120  # the image + input + padding, not the 800x600 page
    assert _eval(browser, "scrollY") > 1000  # it scrolled the CAPTCHA into view


def test_full_view_is_whole_viewport(browser):
    snap = livecapture.snapshot(browser, full=True)
    assert not snap["found"] or snap["w"] >= 700


def test_click_then_type_reaches_the_field(browser):
    snap = livecapture.snapshot(browser)
    # the input is the lower element of the clipped box: click near its bottom-left, then type
    livecapture.send_input(browser, {"type": "click", "x": 20, "y": snap["h"] - 14, "vx": snap["vx"], "vy": snap["vy"]})
    for character in "ab1":
        livecapture.send_input(browser, {"type": "key", "key": character})
    livecapture.send_input(browser, {"type": "key", "key": "Backspace"})
    livecapture.send_input(browser, {"type": "text", "text": "XY"})
    assert _eval(browser, "document.getElementById('captchaCode').value") == "abXY"


def test_rejects_bad_input(browser):
    with pytest.raises(livecapture.LiveViewError):
        livecapture.send_input(browser, {"type": "key", "key": "F13"})
    with pytest.raises(livecapture.LiveViewError):
        livecapture.send_input(browser, {"type": "click", "x": 99999, "y": 1})


def test_connection_is_reused_and_unchanged_frames_skip_the_image(browser):
    first = livecapture.snapshot(browser)
    conn = livecapture._connections[browser]
    again = livecapture.snapshot(browser, known=first["hash"])
    assert livecapture._connections[browser] is conn  # one DevTools connection kept open between frames
    assert again["hash"] == first["hash"] and "image" not in again and "image" in first
    livecapture._connections[browser].ws.close()  # the browser side dropped it: the next call reconnects once
    assert livecapture.snapshot(browser)["image"]
    assert livecapture._connections[browser] is not conn
    livecapture._drop(browser)
    assert browser not in livecapture._connections


def test_recaptcha_badge_is_not_mistaken_for_the_captcha(tmp_path):
    if not CHROMIUM:
        pytest.skip("no real Chromium installed")
    page = (
        "data:text/html,<body style='margin:0'><div style='height:1200px'>form</div>"
        "<div class='grecaptcha-badge' style='position:fixed;bottom:14px;right:0;width:256px;height:60px'>"
        "<iframe src='about:blank#recaptcha' style='width:256px;height:60px'></iframe></div></body>"
    )
    port = livecapture.free_port()
    proc = subprocess.Popen(
        [
            CHROMIUM,
            "--headless=new",
            "--no-sandbox",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={tmp_path}",
            "--window-size=800,600",
            page,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        for _ in range(100):
            try:
                if any(
                    "grecaptcha-badge" in started.get("url", "")
                    for started in json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=1))
                ):
                    break
            except OSError:
                pass
            time.sleep(0.2)
        snap = livecapture.snapshot(port)
        assert snap["found"] is False and snap["w"] >= 700  # no real captcha: the whole page, not a 256x60 logo
    finally:
        livecapture._drop(port)
        os.killpg(proc.pid, signal.SIGKILL)
        proc.wait()


def test_captcha_in_a_closed_shadow_root_gets_its_own_view(tmp_path):
    """Cloudflare Turnstile hides its iframe in a closed shadow root that page JS cannot query."""
    if not CHROMIUM:
        pytest.skip("no real Chromium installed")
    page = (
        "data:text/html,<body style='margin:0'><h1>Form</h1><div id=h style='margin:40px 0 0 100px'></div>"
        "<script>var s=document.getElementById('h').attachShadow({mode:'closed'});"
        "s.innerHTML=\"<iframe src='about:blank%23challenges.cloudflare.com' "
        "style='width:300px;height:65px;border:0'></iframe>\"</script></body>"
    )
    port = livecapture.free_port()
    proc = subprocess.Popen(
        [
            CHROMIUM,
            "--headless=new",
            "--no-sandbox",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={tmp_path}",
            "--window-size=800,600",
            page,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        for _ in range(100):
            try:
                if any(
                    started.get("url", "").startswith("data:")
                    for started in json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=1))
                ):
                    break
            except OSError:
                pass
            time.sleep(0.2)
        time.sleep(1)
        snap = livecapture.snapshot(port)
        assert snap["found"] is True and 300 <= snap["w"] <= 330 and 65 <= snap["h"] <= 90
        assert 85 <= snap["vx"] <= 100 and livecapture.snapshot(port, full=True)["w"] >= 700
    finally:
        livecapture._drop(port)
        os.killpg(proc.pid, signal.SIGKILL)
        proc.wait()
