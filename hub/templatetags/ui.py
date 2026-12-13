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
