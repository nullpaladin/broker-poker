import time

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import redirect

from app.profiles.env_mapping import find_chromium


class RequireChromium:
    """Nothing works without Chrome/Chromium, so every page redirects to the install notice until one is found."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path.startswith((settings.STATIC_URL, "/chromium/")) and not find_chromium():
            if request.path.startswith("/api/"):  # fetch() callers need an error, not an HTML redirect
                return JsonResponse({"error": "Chromium was not found."}, status=503)
            return redirect("chromium")
        return self.get_response(request)


_asset = (0.0, 0)  # (checked at, version)


def asset_version(request):
    """Query string for CSS/JS links, so a browser never keeps an old copy of the run page after an update.
    The folder is re-scanned at most every few seconds, not on every render."""
    global _asset
    now = time.monotonic()
    if now - _asset[0] > 5 or not _asset[0]:
        files = (path for path in settings.STATICFILES_DIRS[0].glob("*") if path.is_file())
        newest = max((path.stat().st_mtime for path in files), default=0)
        _asset = (now, int(newest))
    return {"asset_v": _asset[1]}
