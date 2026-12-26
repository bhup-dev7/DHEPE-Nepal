from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def t(context, en, ne):
    return ne if context["lang"] == "ne" else en


@register.simple_tag(takes_context=True)
def overview(context):
    from django.utils import timezone

    from hub.models import Edition, Message

    user = context["request"].user
    stats: dict[str, int] = {}
    if user.has_perm("hub.view_edition"):
        stats.update(
            submitted=Edition.objects.filter(state="submitted").count(),
            due=Edition.objects.filter(
                state="published", review_due__lte=timezone.localdate()
            ).count(),
            live=Edition.live().count(),
        )
    if user.has_perm("hub.view_message"):
        stats["open"] = Message.objects.filter(resolved=False).count()
    from datetime import timedelta

    from hub.models import Event, Facility, Photograph, Programme, Update

    if user.has_perm("hub.view_edition"):
        live = Edition.live()
        en = set(live.filter(language="en").values_list("slug", flat=True))
        ne = set(live.filter(language="ne").values_list("slug", flat=True))
        stats.update(
            drafts=Edition.objects.filter(state="draft").count(),
            pending=Edition.objects.filter(state="clinical review").count(),
            soon=live.filter(
                review_due__lte=timezone.localdate() + timedelta(days=30)
            ).count(),
            translations=len(en ^ ne),
            alt=Edition.objects.exclude(picture="").filter(alt_text="").count(),
        )
    if user.has_perm("hub.view_photograph"):
        stats.update(
            hero=Photograph.available().filter(placement="hero").count(),
            pending_photos=Photograph.objects.filter(
                archived=False, permission=False
            ).count(),
            future=Photograph.objects.filter(
                archived=False,
                approved=True,
                publication_hold=False,
                starts__gt=timezone.now(),
            ).count(),
        )
    if user.has_perm("hub.view_update"):
        stats.update(
            scheduled=Update.objects.filter(
                status="released", starts__gt=timezone.now()
            ).count(),
            stories=Update.live().count(),
        )
    if user.has_perm("hub.view_event"):
        stats["events"] = Event.objects.filter(
            confirmed=True, date__gte=timezone.localdate()
        ).count()
    if user.has_perm("hub.view_programme"):
        stats["programmes"] = Programme.objects.count()
    if user.has_perm("hub.view_facility"):
        stats["facilities"] = Facility.listed().count()
    if user.has_perm("hub.view_message"):
        stats["recent"] = Message.objects.filter(
            received__gte=timezone.now() - timedelta(days=7)
        ).count()
    return stats


@register.simple_tag(takes_context=True)
def status_label(context, programme):
    if context["lang"] == "en":
        return programme.get_status_display()
    return {
        "proposed": "प्रस्तावित",
        "planned": "योजनामा",
        "pilot": "परीक्षणमा",
        "active": "सञ्चालनमा",
        "completed": "सम्पन्न",
    }[programme.status]


@register.simple_tag(takes_context=True)
def media_label(context, item):
    from hub.catalog import FORMATS

    return FORMATS[item.kind][int(context["lang"] == "ne")]


@register.simple_tag(takes_context=True)
def publication_url(context, item, mode=""):
    """Keep a collection card's language and staff revision when opening it."""
    from urllib.parse import urlencode

    url = f"{context['base']}library/{item.slug}/"
    params = {}
    if context.get("book_preview"):
        params["revision"] = item.pk
    if item.language != context["lang"]:
        params["edition_language"] = item.language
    if mode == "easy" and item.reading.get("panels"):
        params["mode"] = "easy"
    if mode == "print":
        params["print"] = 1
    if params:
        url += "?" + urlencode(params)
    if "mode" in params or "print" in params:
        url += "#book"
    return url


@register.filter
def panel(mapping, number):
    return mapping.get(number)


@register.filter
def lookup(mapping, key):
    return mapping.get(key, "")


@register.filter
def present(field):
    return bool(field and field.storage.exists(field.name))


@register.filter
def highlight(text, term):
    import re

    from django.utils.html import format_html

    match = re.search(re.escape(term), text, re.IGNORECASE) if term else None
    return (
        format_html(
            "{}<mark>{}</mark>{}",
            text[: match.start()],
            match.group(),
            text[match.end() :],
        )
        if match
        else text
    )
