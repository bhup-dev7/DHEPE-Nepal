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


@register.filter
def panel(mapping, number):
    return mapping.get(number)
