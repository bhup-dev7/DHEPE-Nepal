from django.contrib import admin, messages
from django.contrib.admin.models import LogEntry
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Max
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html

from .models import Edition, Event, Facility, Message, Programme, Review, Setting

admin.site.site_header = "DHEPE Nepal · Staff"
admin.site.index_title = "Overview"
admin.site.register([Event, Setting])


@admin.register(Programme)
class ProgrammeAdmin(admin.ModelAdmin):
    list_display = ("title", "language", "status")
    list_filter = ("language", "status")


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ("name", "district", "verified", "updated")
    search_fields = ("name", "district", "services")
    list_filter = ("verified", "province", "language")


@admin.register(Message)
class Inbox(admin.ModelAdmin):
    list_display = ("category", "topic", "received", "resolved")
    list_filter = ("category", "resolved")
    readonly_fields = ("category", "topic", "received", "email", "message", "consent")

    def has_add_permission(self, request):
        return False


class History(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    has_delete_permission = has_change_permission = lambda self, request, obj=None: (
        False
    )


@admin.register(LogEntry)
class Audit(History):
    list_display = (
        "action_time",
        "user",
        "content_type",
        "object_repr",
        "change_message",
    )
    list_filter = ("user", "content_type")


@admin.register(Review)
class Reviews(History):
    list_display = ("edition", "actor", "action", "note", "at")
    list_filter = ("action", "actor")


TRANSITIONS = {
    "submit": ("change", ["draft", "returned"], "submitted"),
    "assess": ("review", ["submitted"], "clinical review"),
    "approve": ("review", ["clinical review"], "approved"),
    "return_work": ("review", ["clinical review"], "returned"),
    "reject": ("review", ["clinical review"], "rejected"),
    "publish": ("publish", ["approved"], "published"),
    "withdraw": ("publish", ["published"], "withdrawn"),
    "schedule": ("publish", ["published"], "scheduled review"),
}


def translator(user):
    return (
        not user.is_superuser and user.groups.filter(name="Translation Editor").exists()
    )


@transaction.atomic
def transition(user, pk, action):
    perm, allowed, target = TRANSITIONS[action]
    obj = Edition.objects.select_for_update().get(pk=pk)
    today = timezone.localdate()
    if not user.has_perm(f"hub.{perm}_edition") or obj.state not in allowed:
        raise PermissionDenied
    if perm == "change" and translator(user) and obj.language != "ne":
        raise PermissionDenied
    if perm == "review" and (
        obj.editor_id == user.pk
        or not user.groups.filter(name="Clinical Reviewer").exists()
    ):
        raise PermissionDenied
    if action == "approve":
        if not user.get_full_name() or obj.review_due <= today:
            raise PermissionDenied
        obj.reviewer = user
        obj.reviewer_name = user.get_full_name()
        obj.reviewed = today
    if action == "publish":
        if not obj.reviewer_id or obj.review_due <= today:
            raise PermissionDenied
        for old in Edition.objects.select_for_update().filter(
            slug=obj.slug, language=obj.language, state="published"
        ):
            old.state = "withdrawn"
            old.save()
            Review.objects.create(edition=old, actor=user, action="superseded")
        obj.published = today
    obj.state = target
    obj.save()
    Review.objects.create(edition=obj, actor=user, action=target, note=obj.review_note)
    return obj


def action_for(key):
    def run(self, request, queryset):
        with transaction.atomic():
            for pk in queryset.values_list("pk", flat=True):
                self.log_change(request, transition(request.user, pk, key), key)
        self.message_user(request, "Workflow updated", messages.SUCCESS)

    run.__name__ = key
    description = key.replace("_", " ").title() + " → " + TRANSITIONS[key][2]
    return admin.action(description=description)(run)


@admin.register(Edition)
class Library(admin.ModelAdmin):
    list_display = (
        "title",
        "kind",
        "language",
        "version",
        "state",
        "review_due",
        "attachment",
    )
    list_filter = ("state", "kind", "language", "condition", "review_due", "featured")
    search_fields = ("title", "slug", "summary")
    readonly_fields = (
        "version",
        "editor",
        "state",
        "reviewer",
        "reviewed",
        "published",
        "attachment",
    )
    actions = [action_for(k) for k in TRANSITIONS]

    def attachment(self, obj):
        if obj and obj.file:
            return format_html(
                '<a href="{}">Download for review</a>',
                reverse("preview", args=[obj.pk]),
            )

    def get_actions(self, request):
        return {
            k: v
            for k, v in super().get_actions(request).items()
            if k in TRANSITIONS
            and request.user.has_perm("hub." + TRANSITIONS[k][0] + "_edition")
        }

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        if obj and obj.state == "clinical review":
            return (
                request.user.has_perm("hub.review_edition")
                and request.user.groups.filter(name="Clinical Reviewer").exists()
                and request.user.pk != obj.editor_id
            )
        return super().has_change_permission(request, obj) and (
            not obj
            or (
                obj.state in ("draft", "returned")
                and (not translator(request.user) or obj.language == "ne")
            )
        )

    def get_readonly_fields(self, request, obj=None):
        if obj and obj.state == "clinical review":
            return [f.name for f in Edition._meta.fields if f.name != "review_note"] + [
                "attachment"
            ]
        return [*self.readonly_fields, "review_note"] + (
            ["slug", "language"] if obj else []
        )

    def save_model(self, request, obj, form, change):
        if change:
            current = Edition.objects.select_for_update().get(pk=obj.pk)
            if (
                not self.has_change_permission(request, current)
                or current.state != obj.state
            ):
                raise PermissionDenied
            if current.state == "clinical review":
                current.review_note = obj.review_note
                current.save(update_fields=["review_note"])
                return
        if translator(request.user) and obj.language != "ne":
            raise PermissionDenied
        if not change:
            obj.version = (
                Edition.objects.filter(slug=obj.slug, language=obj.language).aggregate(
                    Max("version")
                )["version__max"]
                or 0
            ) + 1
        obj.editor = request.user
        obj.save()
        Review.objects.create(edition=obj, actor=request.user, action="edited")
