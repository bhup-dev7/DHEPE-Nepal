from io import BytesIO

from django.core.cache import cache
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.http import FileResponse, Http404, HttpResponse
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


def inventory(preview):
    if not preview:
        return Photograph.available()
    return Photograph.objects.filter(archived=False).exclude(consent="withdrawn")


def pictures(slot, lang, count=1, preview=False):
    if not slot:
        return []
    return [
        localise(p, lang)
        for p in inventory(preview).filter(placement=slot)[:count]
        if p.source_file and p.source_file.storage.exists(p.source_file.name)
    ]


def rendition(asset, size, fmt):
    name = f"pictures/{asset.digest}/{size}.{fmt}"
    if not default_storage.exists(name):
        with asset.source_file.open() as f, Image.open(f) as raw:
            if raw.width * raw.height > 16000000 or raw.format not in ("JPEG", "PNG"):
                raise Http404
            im = ImageOps.exif_transpose(raw).convert("RGB")
            im.thumbnail((size, 3840), Image.Resampling.LANCZOS)
            im.info.clear()
            data = BytesIO()
            im.save(data, format=fmt, quality=78 if fmt != "avif" else 60, speed=8)
            saved = default_storage.save(name, ContentFile(data.getvalue()))
            if saved != name:
                default_storage.delete(saved)
    return name


@require_safe
def photo(request, pk, size, fmt):
    if size not in (200, 320, 480, 640, 800, 960, 1280, 1600, 1920) or fmt not in (
        "webp",
        "jpeg",
        "avif",
    ):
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
    if "natural" in request.GET or size not in (200, 480, 800, 1280) or fmt == "avif":
        try:
            path = rendition(asset, size, fmt)
            return FileResponse(
                default_storage.open(path, "rb"),
                content_type=f"image/{fmt}",
                headers={
                    "Cache-Control": "private, no-store",
                    "X-Robots-Tag": "noindex",
                },
            )
        except (OSError, ValueError, KeyError, Image.DecompressionBombError) as exc:
            raise Http404 from exc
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
