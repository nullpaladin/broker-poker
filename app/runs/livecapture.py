"""Live view of a CAPTCHA in a headless scraper browser.

The scraper's Chromium listens on 127.0.0.1:<port> (``BROKER_POKER_DEBUG_PORT``, see child.py). While a site waits
for a human we open a second DevTools connection to its page, screenshot just the CAPTCHA (or the whole
viewport) and replay the user's clicks/keys. Everything stays on localhost; no scraper code is touched.
"""

import hashlib
import json
import re
import socket
import threading
import time
import urllib.request

from websockets.exceptions import WebSocketException
from websockets.sync.client import connect

_ports: dict[int, int] = {}  # SiteRunStatus.pk -> debugging port
_lock = threading.Lock()


class LiveViewError(Exception):
    pass


def free_port() -> int:
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        return server.getsockname()[1]


def register(site_id: int, port: int) -> None:
    with _lock:
        _ports[site_id] = port


def unregister(site_id: int) -> None:
    with _lock:
        port = _ports.pop(site_id, None)
    if port is not None:
        _drop(port)


def port_for(site_id: int):
    with _lock:
        return _ports.get(site_id)


# Visible captcha-looking nodes -> one padded box, scrolled into view. Falls back to the whole viewport
# (Turnstile can hide in a closed shadow root, and some sites use plain custom widgets).
_MEASURE = """(function (full) {
  var selector = 'iframe[src*="recaptcha"],iframe[src*="hcaptcha"],iframe[src*="challenges.cloudflare"],' +
            'iframe[src*="captcha" i],img[src*="captcha" i],img[id*="captcha" i],' +
            'input[name*="captcha" i],input[id*="captcha" i]';
  function shown(element) {
    for (var node = element; node && node.nodeType === 1; node = node.parentElement) {
      var style = getComputedStyle(node);
      if (style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity) === 0) return false;
    }
    return true;
  }
  var viewWidth = innerWidth, viewHeight = innerHeight, box = null;
  if (!full) document.querySelectorAll(selector).forEach(function (element) {
    var rect = element.getBoundingClientRect();
    if (rect.width < 2 || rect.height < 2 || rect.bottom + scrollY <= 0 || !shown(element) ||
        element.closest('.grecaptcha-badge')) return;  // the badge is only a logo
    var found = {left: rect.left + scrollX, top: rect.top + scrollY,
                 right: rect.right + scrollX, bottom: rect.bottom + scrollY};
    box = box ? {left: Math.min(box.left, found.left), top: Math.min(box.top, found.top),
                 right: Math.max(box.right, found.right), bottom: Math.max(box.bottom, found.bottom)} : found;
  });
  if (!box) return {found: false, x: 0, y: 0, w: viewWidth, h: viewHeight, sx: scrollX, sy: scrollY};
  var pad = 8, height = box.bottom - box.top + 2 * pad;
  if (height <= viewHeight && (box.top - pad < scrollY || box.bottom + pad > scrollY + viewHeight))
    scrollTo(scrollX, Math.max(0, box.top - (viewHeight - height) / 2));
  var x = Math.max(0, box.left - scrollX - pad), y = Math.max(0, box.top - scrollY - pad);
  return {found: true, x: x, y: y, w: Math.min(viewWidth - x, box.right - box.left + 2 * pad),
          h: Math.min(viewHeight - y, height), sx: scrollX, sy: scrollY};
})"""


_CAPTCHA_SRC = re.compile(r"challenges\.cloudflare|turnstile|recaptcha|hcaptcha|captcha", re.I)


def _shadow_captcha_box(connection) -> dict | None:
    """Cloudflare Turnstile (and some other widgets) draw their iframe inside a *closed* shadow root, which page
    JavaScript cannot see. DevTools can, so look through it. Only iframes inside a shadow root count here, which
    also keeps the small reCAPTCHA badge (an ordinary iframe) from being mistaken for the challenge.
    Returns the iframe's box in viewport coordinates, or None."""
    document = connection.call("DOM.getDocument", depth=-1, pierce=True)["root"]
    captcha_node_ids: list[int] = []

    def walk(node, in_shadow):
        if node.get("nodeName") == "IFRAME" and in_shadow:
            flat = node.get("attributes") or []  # [name, value, name, value, ...]
            attributes = dict(zip(flat[::2], flat[1::2]))
            if _CAPTCHA_SRC.search(attributes.get("src", "") + " " + attributes.get("title", "")):
                captcha_node_ids.append(node["nodeId"])
        for child in node.get("children") or []:
            walk(child, in_shadow)
        for shadow_root in node.get("shadowRoots") or []:
            walk(shadow_root, True)
        if node.get("contentDocument"):
            walk(node["contentDocument"], in_shadow)

    walk(document, False)
    box = None
    for node_id in captcha_node_ids:
        try:
            quad = connection.call("DOM.getBoxModel", nodeId=node_id)["model"]["border"]
        except LiveViewError:
            continue
        xs, ys = quad[0::2], quad[1::2]
        left, top, right, bottom = min(xs), min(ys), max(xs), max(ys)
        if right - left < 2 or bottom - top < 2:
            continue
        if box:
            box = {
                "left": min(box["left"], left),
                "top": min(box["top"], top),
                "right": max(box["right"], right),
                "bottom": max(box["bottom"], bottom),
            }
        else:
            box = {"left": left, "top": top, "right": right, "bottom": bottom}
    return box


def _devtools_targets(port: int) -> list:
    """The browser's open targets, from its DevTools HTTP endpoint (localhost only, the scheme is fixed)."""
    url = f"http://127.0.0.1:{int(port)}/json"
    with urllib.request.urlopen(url, timeout=3) as response:  # nosec B310
        return json.load(response)


class DevToolsConnection:
    """A Chrome DevTools Protocol websocket to the first page of the browser listening on ``port``."""

    def __init__(self, port: int):
        try:
            targets = _devtools_targets(port)
        except OSError as error:
            raise LiveViewError(f"the scraper's browser is not reachable ({error})")
        pages = [target for target in targets if target.get("type") == "page" and target.get("webSocketDebuggerUrl")]
        if not pages:
            raise LiveViewError("the scraper's browser has no open page yet")
        self.target = pages[0]["id"]
        self.checked = time.monotonic()
        self.ws = connect(pages[0]["webSocketDebuggerUrl"], max_size=32 * 1024 * 1024, open_timeout=5)
        self._id = 0

    def still_current(self, port: int) -> bool:
        """The page we are attached to is still the browser's first page (checked at most every 2 s)."""
        if time.monotonic() - self.checked < 2:
            return True
        try:
            pages = [target for target in _devtools_targets(port) if target.get("type") == "page"]
        except OSError:
            return False
        self.checked = time.monotonic()
        return bool(pages) and pages[0]["id"] == self.target

    def call(self, method: str, **params):
        self._id += 1
        self.ws.send(json.dumps({"id": self._id, "method": method, "params": params}))
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            message = json.loads(self.ws.recv(timeout=15))
            if message.get("id") == self._id:
                if "error" in message:
                    raise LiveViewError(message["error"].get("message", "DevTools error"))
                return message.get("result", {})
        raise LiveViewError("timed out waiting for the browser")

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


_connections: dict[int, "DevToolsConnection"] = {}
_port_locks: dict[int, threading.Lock] = {}


def _drop(port: int) -> None:
    with _lock:
        connection = _connections.pop(port, None)
    if connection:
        connection.close()


def _with_connection(port: int, action):
    """Run action(connection) on a connection that is kept open between calls (a fresh one per frame costs more
    than the screenshot). Reconnects once if the browser closed it or opened a new page."""
    with _lock:
        port_lock = _port_locks.setdefault(port, threading.Lock())
    with port_lock:
        for attempt in (0, 1):
            try:
                connection = _connections.get(port)
                if connection is not None and not connection.still_current(port):
                    _drop(port)
                    connection = None
                if connection is None:
                    connection = _connections[port] = DevToolsConnection(port)
                return action(connection)
            except (WebSocketException, OSError, TimeoutError):
                _drop(port)
                if attempt:
                    raise LiveViewError("lost the connection to the scraper's browser")


def snapshot(port: int, full: bool = False, known: str = "") -> dict:
    """{image: base64 jpeg, hash, vx, vy, w, h, found} — vx/vy locate the image in viewport coordinates.
    With ``known`` (the hash of the frame the caller already has) an unchanged frame omits the image."""

    def capture(connection):
        result = connection.call(
            "Runtime.evaluate", expression=f"({_MEASURE})({'true' if full else 'false'})", returnByValue=True
        )
        area = result.get("result", {}).get("value")
        if not area:
            raise LiveViewError("could not measure the page")
        search_shadow = not full and not area["found"]
        if search_shadow and time.monotonic() - getattr(connection, "shadow_checked", 0) > 1:
            connection.shadow_checked = time.monotonic()  # slower, so at most once a second
            try:
                connection.shadow_box = _shadow_captcha_box(connection)
            except LiveViewError:
                connection.shadow_box = None
        shadow_box = getattr(connection, "shadow_box", None) if search_shadow else None
        if shadow_box:  # viewport coordinates of a CAPTCHA that page scripts cannot see
            pad, view_width, view_height = 8, area["w"], area["h"]
            x, y = max(0, shadow_box["left"] - pad), max(0, shadow_box["top"] - pad)
            area = dict(
                area,
                found=True,
                x=x,
                y=y,
                w=min(view_width - x, shadow_box["right"] - shadow_box["left"] + 2 * pad),
                h=min(view_height - y, shadow_box["bottom"] - shadow_box["top"] + 2 * pad),
            )
        clip = {
            "x": area["x"] + area["sx"],
            "y": area["y"] + area["sy"],
            "width": max(1, area["w"]),
            "height": max(1, area["h"]),
            "scale": 1,
        }
        shot = connection.call(
            "Page.captureScreenshot",
            format="jpeg",
            quality=70,
            captureBeyondViewport=False,
            optimizeForSpeed=True,
            clip=clip,
        )
        digest = hashlib.md5(shot["data"].encode(), usedforsecurity=False).hexdigest()  # only spots an unchanged frame
        frame = {
            "hash": digest,
            "vx": area["x"],
            "vy": area["y"],
            "w": area["w"],
            "h": area["h"],
            "found": area["found"],
        }
        if digest != known:
            frame["image"] = shot["data"]
        return frame

    return _with_connection(port, capture)


_KEYS = {
    "Backspace": (8, "Backspace"),
    "Tab": (9, "Tab"),
    "Enter": (13, "Enter"),
    "Escape": (27, "Escape"),
    "Delete": (46, "Delete"),
    "ArrowLeft": (37, "ArrowLeft"),
    "ArrowUp": (38, "ArrowUp"),
    "ArrowRight": (39, "ArrowRight"),
    "ArrowDown": (40, "ArrowDown"),
    "Home": (36, "Home"),
    "End": (35, "End"),
}


def send_input(port: int, event: dict) -> None:
    """event: click {x,y,vx,vy} | key {key} | text {text} | scroll {x,y,vx,vy,dy}. Coordinates are
    relative to the last frame (x,y) plus the frame's viewport origin (vx,vy)."""
    kind = event.get("type")

    def replay(connection):
        if kind in ("click", "scroll"):
            x = float(event["x"]) + float(event.get("vx", 0))
            y = float(event["y"]) + float(event.get("vy", 0))
            if not (0 <= x <= 10000 and 0 <= y <= 10000):
                raise LiveViewError("coordinates out of range")
            if kind == "scroll":
                connection.call(
                    "Input.dispatchMouseEvent",
                    type="mouseWheel",
                    x=x,
                    y=y,
                    deltaX=0,
                    deltaY=max(-2000, min(2000, float(event.get("dy", 0)))),
                )
                return
            connection.call("Input.dispatchMouseEvent", type="mouseMoved", x=x - 4, y=y - 3)
            connection.call("Input.dispatchMouseEvent", type="mouseMoved", x=x, y=y)
            time.sleep(0.02)
            connection.call(
                "Input.dispatchMouseEvent", type="mousePressed", x=x, y=y, button="left", clickCount=1, buttons=1
            )
            time.sleep(0.03)
            connection.call("Input.dispatchMouseEvent", type="mouseReleased", x=x, y=y, button="left", clickCount=1)
        elif kind == "key":
            key = str(event.get("key", ""))
            if key in _KEYS:
                key_code, code = _KEYS[key]
                base = {"key": key, "code": code, "windowsVirtualKeyCode": key_code, "nativeVirtualKeyCode": key_code}
                connection.call("Input.dispatchKeyEvent", type="rawKeyDown", **base)
                connection.call("Input.dispatchKeyEvent", type="keyUp", **base)
            elif len(key) == 1:
                connection.call("Input.dispatchKeyEvent", type="keyDown", key=key, text=key)
                connection.call("Input.dispatchKeyEvent", type="keyUp", key=key)
            else:
                raise LiveViewError("unsupported key")
        elif kind == "text":
            connection.call("Input.insertText", text=str(event.get("text", ""))[:200])
        else:
            raise LiveViewError("unknown input type")

    return _with_connection(port, replay)


def encode_jpeg_response(frame: dict) -> dict:
    """Frame for the API: a data URL (absent when unchanged) plus the geometry the client needs for click mapping."""
    response = {key: frame[key] for key in ("hash", "vx", "vy", "w", "h", "found")}
    if "image" in frame:
        response["image"] = "data:image/jpeg;base64," + frame["image"]
    else:
        response["same"] = True
    return response
