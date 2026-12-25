from io import BytesIO

from django.core.cache import cache
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_safe
from PIL import Image, ImageOps

from .catalog import CONDITIONS
from .models import Photograph


def localise(photo, lang):
    for field in ("title", "alt", "caption", "note"):
        setattr(
            photo,
            "display_" + field,
            getattr(photo, field + ("_ne" if lang == "ne" else "")),
        )
    photo.target = ("conditions/" if photo.destination in CONDITIONS else "") + (
        photo.destination or "about"
    )
    return photo


def pictures(slot, lang, count=1):
    if not slot:
        return []
    return [
        localise(p, lang)
        for p in Photograph.available().filter(placement=slot)[:count]
        if p.source_file and p.source_file.storage.exists(p.source_file.name)
    ]


@require_safe
def photo(request, pk, size, fmt):
    if size not in (200, 480, 800, 1280) or fmt not in ("webp", "jpeg"):
        raise Http404
    staff = "preview" in request.GET
    if staff and not (
        request.user.is_active
        and request.user.is_staff
        and request.user.has_perm("hub.view_photograph")
    ):
        raise Http404
    asset = get_object_or_404(
        Photograph.objects.all() if staff else Photograph.available(), pk=pk
    )
    if not asset.source_file or not asset.source_file.storage.exists(
        asset.source_file.name
    ):
        raise Http404
    center = (
        (asset.mobile_x, asset.mobile_y)
        if size <= 480
        else (asset.desktop_x, asset.desktop_y)
    )
    token = f"photo:{asset.digest}:{size}:{fmt}:{center[0]}:{center[1]}"
    data = cache.get(token)
    if not data:
        try:
            with asset.source_file.open() as f, Image.open(f) as raw:
                if raw.width * raw.height > 16000000 or raw.format not in (
                    "JPEG",
                    "PNG",
                ):
                    raise Http404
                im = ImageOps.exif_transpose(raw).convert("RGB")
                width = min(size, im.width)
                out = ImageOps.fit(
                    im,
                    (width, max(1, round(width * (0.85 if size == 480 else 0.7)))),
                    Image.Resampling.LANCZOS,
                    centering=tuple(i / 100 for i in center),
                )
                out.info.clear()
                buf = BytesIO()
                out.save(buf, format=fmt, quality=82)
                data = buf.getvalue()
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            raise Http404 from exc
        cache.set(token, data, 3600)
    return HttpResponse(
        data,
        content_type="image/" + fmt,
        headers={"Cache-Control": "private, no-store", "X-Robots-Tag": "noindex"},
    )
