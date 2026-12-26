"""Short-lived desktop preview of photos already in the local review gallery."""

import hashlib
import re
import secrets
import time
from pathlib import Path

from django.conf import settings
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

COOKIE = "dhepe_local_gallery"


def local(request):
    return (
        settings.DEBUG
        and request.META.get("REMOTE_ADDR") == "127.0.0.1"
        and request.get_host() == "127.0.0.1:8000"
    )


def gallery_files(request):
    if not local(request) or COOKIE not in request.COOKIES:
        return ()
    if request.get_signed_cookie(COOKIE, default="", max_age=3600) != "gallery":
        return ()
    gallery = Path(settings.MEDIA_ROOT) / "web-review" / "en-gallery.html"
    if not gallery.is_file():
        return ()
    return tuple(
        set(re.findall(r'href="\.\./([0-9a-f]{32}\.jpg)"', gallery.read_text("utf-8")))
    )


@never_cache
@require_http_methods(["GET", "POST"])
def enter(request):
    if not local(request):
        raise Http404
    if request.method == "GET":
        response = render(request, "local_preview.html")
        response["Referrer-Policy"] = "same-origin"
        response["Content-Security-Policy"] = (
            "default-src 'none'; script-src 'self'; form-action 'self'; frame-ancestors 'none'"
        )
        return response
    response = redirect("/ne/" if request.POST.get("lang") == "ne" else "/en/")
    if request.POST.get("exit"):
        response.delete_cookie(COOKIE)
        return response
    token = request.POST.get("ticket", "")
    if not re.fullmatch("[0-9a-f]{64}", token):
        raise Http404
    ticket = Path(settings.MEDIA_ROOT) / ".local-gallery-ticket"
    try:
        if not 0 <= time.time() - ticket.stat().st_mtime < 90:
            raise Http404
        if not secrets.compare_digest(
            ticket.read_bytes(), hashlib.sha256(token.encode()).digest()
        ):
            raise Http404
        ticket.unlink()
    except OSError as exc:
        raise Http404 from exc
    response.set_signed_cookie(
        COOKIE, "gallery", max_age=3600, httponly=True, samesite="Strict"
    )
    return response
