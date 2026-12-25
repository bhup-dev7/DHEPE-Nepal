"""Build public-only language and discovery metadata from the rendered records."""

import json

from django.conf import settings

from .models import Edition, Programme, Update


def describe(ctx, request):
    if ctx.get("review_mode"):
        return
    origin = settings.ORIGIN
    lang = ctx["lang"]
    area, key = ctx["area"], ctx["key"]
    alternate = ctx["alt"].split("?")[0] if ctx.get("alt") else ""
    other = "ne" if lang == "en" else "en"
    page = ctx["canonical"]
    title = ctx["title"]
    item = ctx.get("item")
    translation = alternate == ctx["opposite"] + request.path[4:]
    if key and area == "library":
        translation = bool(
            item
            and Edition.live()
            .filter(language=other, slug=key)
            .exclude(kind="condition")
            .exists()
        )
    if key and area == "programmes":
        translation = bool(
            ctx.get("program")
            and Programme.objects.filter(language=other, slug=key).exists()
        )
    if key and area == "news":
        translation = Update.live().filter(language=other, slug=key).exists()
    ctx.update(
        alternates={lang: page, **({other: origin + alternate} if translation else {})},
        origin_url=origin,
    )
    if item:
        ctx["meta"] = item.seo_description or item.summary
    if ctx.get("copy"):
        ctx["meta"] = ctx["copy"][:230]
    if ctx.get("program"):
        ctx["meta"] = ctx["program"].objective[:230]
    if ctx.get("subject") and not item:
        ctx["meta"] = ctx["subject"]["focus"]
    nodes = [
        {
            "@type": "Organization",
            "name": "Health Care Association of Nepal",
            "alternateName": "HCAN",
            "url": "https://www.hcanepal.org.np/",
            "logo": origin + "/static/hcan.webp",
        }
    ]
    if area:
        crumbs = [("गृहपृष्ठ" if lang == "ne" else "Home", origin + ctx["base"])]
        if key and ctx.get("parent"):
            crumbs.append((ctx["parent"], origin + ctx["base"] + area + "/"))
        crumbs.append((title, page))
        nodes.append(
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": j, "name": name, "item": link}
                    for j, (name, link) in enumerate(crumbs, 1)
                ],
            }
        )
    entry = {"@type": "WebPage", "inLanguage": lang, "name": title, "url": page}
    if item:
        entry.update(
            {
                "@type": "MedicalWebPage" if area == "conditions" else "Article",
                "headline": title,
                "description": item.summary,
            }
        )
        if item.reviewed and area == "conditions":
            entry["lastReviewed"] = item.reviewed.isoformat()
        if item.published:
            entry["datePublished"] = item.published.isoformat()
        if item.kind == "video" and item.picture and item.published and item.file:
            entry["video"] = {
                "@type": "VideoObject",
                "name": title,
                "description": item.summary,
                "thumbnailUrl": origin + f"/copd-media/{item.pk}/picture/",
                "uploadDate": item.published.isoformat(),
                "contentUrl": origin + f"/copd-media/{item.pk}/file/",
            }
    if ctx.get("story"):
        entry.update(
            {
                "@type": "Article",
                "headline": title,
                "datePublished": ctx["story"].starts.isoformat(),
            }
        )
    if ctx.get("event"):
        event = ctx["event"]
        entry.update(
            {
                "@type": "Event",
                "startDate": (event.starts_at or event.date).isoformat(),
                "location": {"@type": "Place", "name": event.place},
            }
        )
        if event.end_date:
            entry["endDate"] = event.end_date.isoformat()
    nodes.append(entry)
    ctx["schema"] = (
        json.dumps(
            {"@context": "https://schema.org", "@graph": nodes}, ensure_ascii=False
        )
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )
