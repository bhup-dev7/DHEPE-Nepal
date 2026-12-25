import re
from itertools import groupby
from pathlib import Path

from django.contrib.admin.views.decorators import staff_member_required
from django.http import FileResponse, Http404, HttpResponse, StreamingHttpResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from hub.catalog import CONDITIONS, SECTIONS
from hub.models import Edition


@staff_member_required
@never_cache
def preview(request, lang, pk):
    from hub.views import page

    if not request.user.has_perm("hub.view_edition"):
        raise Http404
    item = get_object_or_404(Edition, pk=pk, condition="copd", language=lang)
    return page(
        request,
        lang,
        "conditions" if item.kind == "condition" else "library",
        item.slug,
        review_item=item,
    )


def stream_chunk(file, remaining):
    try:
        while remaining:
            part = file.read(min(65536, remaining))
            if not part:
                break
            remaining -= len(part)
            yield part
    finally:
        file.close()


@require_safe
def media(request, pk, slot):
    if slot not in ("picture", "subtitles", "file"):
        raise Http404
    staff = request.GET.get("preview") == "1"
    if staff and not (
        request.user.is_staff and request.user.has_perm("hub.view_edition")
    ):
        raise Http404
    item = get_object_or_404(Edition.objects if staff else Edition.live(), pk=pk)
    file = getattr(item, slot)
    if not file or (slot == "file" and item.kind != "video"):
        raise Http404
    types = {
        ".vtt": "text/vtt",
        ".jpg": "image/jpeg",
        ".png": "image/png",
        ".mp4": "video/mp4",
    }
    ext = Path(file.name).suffix.lower()
    if ext not in types:
        raise Http404
    try:
        byte_range = request.headers.get("Range") if slot == "file" else None
        if (
            byte_range
            and (match := re.fullmatch(r"bytes=(\d{0,20})-(\d{0,20})", byte_range))
            and any(match.groups())
        ):
            first, last = match.groups()
            size = file.size
            start = int(first) if first else max(0, size - int(last))
            end = min(size - 1, int(last)) if first and last else size - 1
            if start > end:
                return HttpResponse(
                    status=416, headers={"Content-Range": f"bytes */{size}"}
                )
            handle = file.open("rb")
            handle.seek(start)
            response = StreamingHttpResponse(
                stream_chunk(handle, end - start + 1),
                status=206,
                content_type=types[ext],
            )
            response["Content-Length"] = end - start + 1
            response["Content-Range"] = f"bytes {start}-{end}/{size}"
        else:
            response = FileResponse(file.open("rb"), content_type=types[ext])
        if slot == "file":
            response["Accept-Ranges"] = "bytes"
    except FileNotFoundError:
        raise Http404
    response["Cache-Control"] = "private, no-store"
    response["Content-Security-Policy"] = "sandbox"
    return response


def compose(ctx, request, selected=None):
    lang = ctx["lang"]
    staff = selected is not None
    source = (
        Edition.objects.exclude(state__in=["rejected", "withdrawn", "archived"])
        if staff
        else Edition.live()
    )
    from hub.book import KINDS

    source = source.exclude(kind__in=KINDS)
    rows = (
        source.filter(condition="copd", language=lang)
        .prefetch_related("blocks")
        .order_by("version", "pk")
    )
    unique = {e.slug: e for e in rows}
    if selected:
        if selected.slug in unique and unique[selected.slug].pk == selected.pk:
            selected = unique[selected.slug]
        unique[selected.slug] = selected
    editions = sorted(unique.values(), key=lambda e: (e.position, e.pk))

    def address(e):
        if staff:
            return f"/review/copd/{e.language}/{e.pk}/"
        return (
            f"/{lang}/conditions/copd/"
            if e.kind == "condition"
            else f"/{lang}/library/{e.slug}/"
        )

    for e in editions:
        e.address = address(e)
        for field in ("picture", "file", "subtitles"):
            upload = getattr(e, field)
            if upload and not upload.storage.exists(upload.name):
                setattr(e, field, None)
        groups: dict[str, list] = {}
        for block in e.blocks.all():
            groups.setdefault(block.kind, []).append(block)
        e.parts = groups
        e.instructions = [
            b
            for b in e.blocks.all()
            if b.kind in ("steps", "tip", "text", "question", "next")
        ]
        e.panels = {b.position: b for b in groups.get("panel", [])}
        e.badge = next(
            (b.symbol for b in groups.get("next", []) + e.instructions if b.symbol),
            "BookOpen",
        )
        e.more = [
            (k, v[int(lang == "ne")], getattr(e, k))
            for k, v in SECTIONS.items()
            if k != "overview" and getattr(e, k)
        ]
    index = unique.get("copd")
    item = unique.get(ctx["key"])
    if ctx["area"] == "library" and not item:
        raise Http404
    alert = unique.get("copd-flare-ups")
    if alert and alert.layout != "urgent":
        alert = None
    papers = [e for e in editions if e.layout in ("paper", "urgent")]
    clips = [e for e in editions if e.kind == "video" and e.file]
    if item and item in papers:
        clips = [
            clip
            for clip in clips
            if clip.slug == item.slug + "-video"
            or any(b.body == item.slug for b in clip.parts.get("related", []))
        ]
    if item and item.kind == "video":
        clips = [clip for clip in clips if clip.playlist == item.playlist]
    series = [
        (name, list(items))
        for name, items in groupby(
            sorted(clips, key=lambda c: c.playlist), key=lambda c: c.playlist
        )
    ]
    recommended = [
        (b.body, ctx["conditions"][b.body])
        for b in getattr(index, "parts", {}).get("related", [])
        if b.body in CONDITIONS
    ]
    if item:
        item.associated = [
            unique[b.body]
            for b in item.parts.get("related", [])
            if b.body in unique and b.body != item.slug
        ]
    ctx.update(
        copd=True,
        review_mode=staff,
        item=item,
        module=index,
        papers=papers,
        alerts=alert,
        series=series,
        related_topics=recommended
        or [(k, v) for k, v in ctx["conditions"].items() if k != "copd"],
        leaflet=next((e for e in editions if e.layout == "leaflet"), None),
        extras=[
            e for e in editions if e.kind not in ("condition", "video") and not e.layout
        ],
        panel_order=range(1, 7),
        daily=unique.get("copd-daily-care"),
        risk=unique.get("copd-risks"),
        care=unique.get("copd-caregiver"),
        origin=address(index) if index else f"/{lang}/conditions/copd/",
        is_index=ctx["area"] == "conditions",
    )
    ctx["title"] = ctx["conditions"]["copd"]
    if item:
        ctx.update(title=item.title, meta=item.seo_description or item.summary)
        if item in papers:
            n = papers.index(item)
            ctx["number"] = n + 1
            ctx["minutes"] = max(
                1,
                (
                    len(item.overview.split())
                    + sum(len(b.body.split()) for b in item.blocks.all())
                    + 179
                )
                // 180,
            )
            ctx["previous"] = papers[n - 1] if n else None
            ctx["following"] = papers[n + 1] if n + 1 < len(papers) else None
    if staff:
        alt = (
            Edition.objects.filter(condition="copd", slug=selected.slug)
            .exclude(language=lang)
            .order_by("-version")
            .first()
        )
        ctx["alt"] = address(alt) if alt else None
