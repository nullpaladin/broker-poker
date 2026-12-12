"""Live view of a CAPTCHA in a headless scraper browser.

The scraper's Chromium listens on 127.0.0.1:<port> (``BP_DEBUG_PORT``, see child.py). While a site waits
for a human we open a second DevTools connection to its page, screenshot just the CAPTCHA (or the whole
viewport) and replay the user's clicks/keys. Everything stays on localhost; no scraper code is touched.
"""
import hashlib
import re
import json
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
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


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
  var sel = 'iframe[src*="recaptcha"],iframe[src*="hcaptcha"],iframe[src*="challenges.cloudflare"],' +
            'iframe[src*="captcha" i],img[src*="captcha" i],img[id*="captcha" i],input[name*="captcha" i],input[id*="captcha" i]';
  function shown(e) {
    for (var n = e; n && n.nodeType === 1; n = n.parentElement) {
      var s = getComputedStyle(n);
      if (s.display === 'none' || s.visibility === 'hidden' || parseFloat(s.opacity) === 0) return false;
    }
    return true;
  }
  var vw = innerWidth, vh = innerHeight, box = null;
  if (!full) document.querySelectorAll(sel).forEach(function (e) {
    var r = e.getBoundingClientRect();
    if (r.width < 2 || r.height < 2 || r.bottom + scrollY <= 0 || !shown(e) || e.closest('.grecaptcha-badge')) return;  // the badge is only a logo
    box = box ? {l: Math.min(box.l, r.left + scrollX), t: Math.min(box.t, r.top + scrollY),
                 r: Math.max(box.r, r.right + scrollX), b: Math.max(box.b, r.bottom + scrollY)}
              : {l: r.left + scrollX, t: r.top + scrollY, r: r.right + scrollX, b: r.bottom + scrollY};
  });
  if (!box) return {found: false, x: 0, y: 0, w: vw, h: vh, sx: scrollX, sy: scrollY};
  var pad = 8, h = box.b - box.t + 2 * pad;
  if (h <= vh && (box.t - pad < scrollY || box.b + pad > scrollY + vh)) scrollTo(scrollX, Math.max(0, box.t - (vh - h) / 2));
  var x = Math.max(0, box.l - scrollX - pad), y = Math.max(0, box.t - scrollY - pad);
  return {found: true, x: x, y: y, w: Math.min(vw - x, box.r - box.l + 2 * pad), h: Math.min(vh - y, h), sx: scrollX, sy: scrollY};
})"""


_CAPTCHA_SRC = re.compile(r"challenges\.cloudflare|turnstile|recaptcha|hcaptcha|captcha", re.I)


def _shadow_captcha_box(c) -> dict | None:
    """Cloudflare Turnstile (and some other widgets) draw their iframe inside a *closed* shadow root, which page
    JavaScript cannot see. DevTools can, so look through it. Only iframes inside a shadow root count here, which
    also keeps the small reCAPTCHA badge (an ordinary iframe) from being mistaken for the challenge.
    Returns the iframe's box in viewport coordinates, or None."""
    doc = c.call("DOM.getDocument", depth=-1, pierce=True)["root"]
    hits: list[int] = []

    def walk(n, in_shadow):
        if n.get("nodeName") == "IFRAME" and in_shadow:
            a = n.get("attributes") or []
            attrs = dict(zip(a[::2], a[1::2]))
            if _CAPTCHA_SRC.search(attrs.get("src", "") + " " + attrs.get("title", "")):
                hits.append(n["nodeId"])
        for k in n.get("children") or []:
            walk(k, in_shadow)
        for k in n.get("shadowRoots") or []:
            walk(k, True)
        if n.get("contentDocument"):
            walk(n["contentDocument"], in_shadow)
    walk(doc, False)
    box = None
    for nid in hits:
        try:
            q = c.call("DOM.getBoxModel", nodeId=nid)["model"]["border"]
        except LiveViewError:
            continue
        xs, ys = q[0::2], q[1::2]
        l, t, r, b = min(xs), min(ys), max(xs), max(ys)
        if r - l < 2 or b - t < 2:
            continue
        box = {"l": l, "t": t, "r": r, "b": b} if not box else {
            "l": min(box["l"], l), "t": min(box["t"], t), "r": max(box["r"], r), "b": max(box["b"], b)}
    return box


class _Cdp:
    def __init__(self, port: int):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=3) as r:
                targets = json.load(r)
        except OSError as e:
            raise LiveViewError(f"the scraper's browser is not reachable ({e})")
        pages = [t for t in targets if t.get("type") == "page" and t.get("webSocketDebuggerUrl")]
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
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=3) as r:
                pages = [t for t in json.load(r) if t.get("type") == "page"]
        except OSError:
            return False
        self.checked = time.monotonic()
        return bool(pages) and pages[0]["id"] == self.target

    def call(self, method: str, **params):
        self._id += 1
        self.ws.send(json.dumps({"id": self._id, "method": method, "params": params}))
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            msg = json.loads(self.ws.recv(timeout=15))
            if msg.get("id") == self._id:
                if "error" in msg:
                    raise LiveViewError(msg["error"].get("message", "DevTools error"))
                return msg.get("result", {})
        raise LiveViewError("timed out waiting for the browser")

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


_conns: dict[int, "_Cdp"] = {}
_port_locks: dict[int, threading.Lock] = {}


def _drop(port: int) -> None:
    with _lock:
        c = _conns.pop(port, None)
    if c:
        c.close()


def _with_connection(port: int, fn):
    """Run fn(cdp) on a connection that is kept open between calls (a fresh one per frame costs more than
    the screenshot). Reconnects once if the browser closed it or opened a new page."""
    with _lock:
        lock = _port_locks.setdefault(port, threading.Lock())
    with lock:
        for attempt in (0, 1):
            try:
                c = _conns.get(port)
                if c is not None and not c.still_current(port):
                    _drop(port)
                    c = None
                if c is None:
                    c = _conns[port] = _Cdp(port)
                return fn(c)
            except (WebSocketException, OSError, TimeoutError):
                _drop(port)
                if attempt:
                    raise LiveViewError("lost the connection to the scraper's browser")


def snapshot(port: int, full: bool = False, known: str = "") -> dict:
    """{image: base64 jpeg, hash, vx, vy, w, h, found} — vx/vy locate the image in viewport coordinates.
    With ``known`` (the hash of the frame the caller already has) an unchanged frame omits the image."""
    def go(c):
        res = c.call("Runtime.evaluate", expression=f"({_MEASURE})({'true' if full else 'false'})", returnByValue=True)
        m = res.get("result", {}).get("value")
        if not m:
            raise LiveViewError("could not measure the page")
        if not full and not m["found"] and time.monotonic() - getattr(c, "shadow_checked", 0) > 1:
            c.shadow_checked = time.monotonic()  # looking through shadow roots is slower: at most once a second
            try:
                c.shadow_box = _shadow_captcha_box(c)
            except LiveViewError:
                c.shadow_box = None
        sb = getattr(c, "shadow_box", None) if not full and not m["found"] else None
        if sb:  # viewport coordinates of a CAPTCHA that page scripts cannot see
            pad, vw, vh = 8, m["w"], m["h"]
            x, y = max(0, sb["l"] - pad), max(0, sb["t"] - pad)
            m = dict(m, found=True, x=x, y=y, w=min(vw - x, sb["r"] - sb["l"] + 2 * pad), h=min(vh - y, sb["b"] - sb["t"] + 2 * pad))
        shot = c.call("Page.captureScreenshot", format="jpeg", quality=70, captureBeyondViewport=False,
                      optimizeForSpeed=True, clip={"x": m["x"] + m["sx"], "y": m["y"] + m["sy"],
                                                   "width": max(1, m["w"]), "height": max(1, m["h"]), "scale": 1})
        h = hashlib.md5(shot["data"].encode()).hexdigest()
        out = {"hash": h, "vx": m["x"], "vy": m["y"], "w": m["w"], "h": m["h"], "found": m["found"]}
        if h != known:
            out["image"] = shot["data"]
        return out
    return _with_connection(port, go)


_KEYS = {"Backspace": (8, "Backspace"), "Tab": (9, "Tab"), "Enter": (13, "Enter"), "Escape": (27, "Escape"),
         "Delete": (46, "Delete"), "ArrowLeft": (37, "ArrowLeft"), "ArrowUp": (38, "ArrowUp"),
         "ArrowRight": (39, "ArrowRight"), "ArrowDown": (40, "ArrowDown"), "Home": (36, "Home"), "End": (35, "End")}


def send_input(port: int, ev: dict) -> None:
    """ev: click {x,y,vx,vy} | key {key} | text {text} | scroll {x,y,vx,vy,dy}. Coordinates are
    relative to the last frame (x,y) plus the frame's viewport origin (vx,vy)."""
    kind = ev.get("type")

    def go(c):
        if kind in ("click", "scroll"):
            x = float(ev["x"]) + float(ev.get("vx", 0))
            y = float(ev["y"]) + float(ev.get("vy", 0))
            if not (0 <= x <= 10000 and 0 <= y <= 10000):
                raise LiveViewError("coordinates out of range")
            if kind == "scroll":
                c.call("Input.dispatchMouseEvent", type="mouseWheel", x=x, y=y, deltaX=0,
                       deltaY=max(-2000, min(2000, float(ev.get("dy", 0)))))
                return
            c.call("Input.dispatchMouseEvent", type="mouseMoved", x=x - 4, y=y - 3)
            c.call("Input.dispatchMouseEvent", type="mouseMoved", x=x, y=y)
            time.sleep(0.02)
            c.call("Input.dispatchMouseEvent", type="mousePressed", x=x, y=y, button="left", clickCount=1, buttons=1)
            time.sleep(0.03)
            c.call("Input.dispatchMouseEvent", type="mouseReleased", x=x, y=y, button="left", clickCount=1)
        elif kind == "key":
            key = str(ev.get("key", ""))
            if key in _KEYS:
                vk, code = _KEYS[key]
                base = {"key": key, "code": code, "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk}
                c.call("Input.dispatchKeyEvent", type="rawKeyDown", **base)
                c.call("Input.dispatchKeyEvent", type="keyUp", **base)
            elif len(key) == 1:
                c.call("Input.dispatchKeyEvent", type="keyDown", key=key, text=key)
                c.call("Input.dispatchKeyEvent", type="keyUp", key=key)
            else:
                raise LiveViewError("unsupported key")
        elif kind == "text":
            c.call("Input.insertText", text=str(ev.get("text", ""))[:200])
        else:
            raise LiveViewError("unknown input type")
    return _with_connection(port, go)


def encode_jpeg_response(snap: dict) -> dict:
    """Frame for the API: a data URL (absent when unchanged) plus the geometry the client needs for click mapping."""
    out = {k: snap[k] for k in ("hash", "vx", "vy", "w", "h", "found")}
    if "image" in snap:
        out["image"] = "data:image/jpeg;base64," + snap["image"]
    else:
        out["same"] = True
    return out
