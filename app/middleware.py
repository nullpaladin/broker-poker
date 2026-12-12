from django.conf import settings
from django.shortcuts import redirect

from app.profiles.env_mapping import find_chromium


class RequireChromium:
    """Nothing works without Chrome/Chromium, so every page redirects to the install notice until one is found."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path.startswith((settings.STATIC_URL, "/chromium/")) and not find_chromium():
            return redirect("chromium")
        return self.get_response(request)


def asset_version(request):
    """Query string for CSS/JS links, so a browser never keeps an old copy of the run page after an update."""
    newest = max((p.stat().st_mtime for p in (settings.STATICFILES_DIRS[0]).glob("*") if p.is_file()), default=0)
    return {"asset_v": int(newest)}
