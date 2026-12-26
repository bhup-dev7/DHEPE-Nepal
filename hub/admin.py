from datetime import timedelta

from django import forms
from django.contrib import admin, messages
from django.contrib.admin.helpers import ActionForm
from django.contrib.admin.models import LogEntry
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Max
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html

from .models import (
    Edition,
    Event,
    Facility,
    LearningBlock,
    Message,
    Photograph,
    Programme,
    Review,
    Setting,
    Update,
)
from .photo_form import PhotoForm, placements, section_path

admin.site.site_header = "DHEPE Nepal · Staff"
admin.site.index_title = "Overview"
admin.site.register(Setting)


@admin.register(Programme)
class ProgrammeAdmin(admin.ModelAdmin):
    search_fields = ("title", "slug")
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
    "archive": ("change", ["draft", "returned"], "archived"),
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
        or obj.review_set.filter(
            actor=user, action__in=["edited", "draft imported", "revision created"]
        ).exists()
        or not user.groups.filter(name="Clinical Reviewer").exists()
    ):
        raise PermissionDenied
    if action in ("approve", "publish") and obj.kind in (
        "illustrated",
        "outreach",
        "fiction",
    ):
        from .book import release_ready

        if not release_ready(obj):
            raise PermissionDenied(
                "Check public artwork, permissions, accessible text and reading test evidence before approval."
            )
    if action in ("approve", "publish") and obj.condition == "copd":
        if obj.layout == "leaflet" and list(
            obj.blocks.filter(kind="panel").values_list("position", flat=True)
        ) != list(range(1, 7)):
            raise PermissionDenied("Six unique panels are required.")
        if (
            obj.layout == "leaflet"
            and action == "publish"
            and not Edition.ready_leaflets().filter(pk=obj.pk).exists()
        ):
            raise PermissionDenied(
                "Release the risk, daily care, caregiver and warning sheets with a verified local contact first."
            )
        if obj.layout == "urgent" and not all(
            obj.blocks.filter(kind=k).exclude(body="").exists()
            for k in ("warning", "today")
        ):
            raise PermissionDenied("Both levels of advice are required.")
        if any(
            not b.verification.strip() or not b.heading.strip() or not b.body.strip()
            for b in obj.blocks.filter(kind="contact")
        ):
            raise PermissionDenied("Verification missing.")
        if (obj.picture or obj.subtitles or obj.file) and not obj.rights.strip():
            raise PermissionDenied("Media rights missing.")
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


class EditionForm(forms.ModelForm):
    class Meta:
        model = Edition
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        from .reader_form import ReadingField

        super().__init__(*args, **kwargs)
        if "reading" in self.fields:
            field = ReadingField()
            field.initial_index = self.instance.reading or {}
            self.fields["reading"] = field


@admin.register(Edition)
class Library(admin.ModelAdmin):
    form = EditionForm
    list_display = (
        "title",
        "kind",
        "language",
        "version",
        "state",
        "review_due",
        "preview_link",
        "attachment",
    )
    list_filter = (
        "layout",
        "playlist",
        "state",
        "kind",
        "language",
        "condition",
        "review_due",
        "featured",
    )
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
    actions = [action_for(k) for k in TRANSITIONS] + ["revise"]

    @admin.action(description="Copy to a new draft for review", permissions=["add"])
    @transaction.atomic
    def revise(self, request, queryset):
        """Copy locked content while leaving the original in service."""
        for prior in queryset.select_for_update():
            if translator(request.user) and prior.language != "ne":
                raise PermissionDenied
            versions = Edition.objects.filter(slug=prior.slug, language=prior.language)
            if versions.filter(
                state__in=[
                    "draft",
                    "returned",
                    "submitted",
                    "clinical review",
                    "approved",
                ]
            ).exists():
                self.message_user(
                    request,
                    f"{prior}: an open revision already exists.",
                    messages.WARNING,
                )
                continue
            blocks = list(prior.blocks.all())
            previous = prior.pk
            prior.pk = None
            prior.reader_verified = False
            prior.release_checks = ""
            prior.version = versions.aggregate(Max("version"))["version__max"] + 1
            prior.state = "draft"
            prior.review_due = timezone.localdate() + timedelta(days=180)
            prior.editor = request.user
            prior.published = prior.reviewed = prior.reviewer = None
            prior.reviewer_name = prior.review_note = ""
            prior.save(force_insert=True)
            for block in blocks:
                block.pk = None
                block.edition = prior
                if block.kind == "contact":
                    block.verification = ""
                block.save(force_insert=True)
            Review.objects.create(
                edition=prior,
                actor=request.user,
                action="revision created",
                note=f"Based on edition {previous}",
            )
            self.log_addition(request, prior, "Created new draft for review.")
            self.message_user(request, f"Created {prior}", messages.SUCCESS)

    @admin.display(description="Review preview")
    def preview_link(self, obj):
        if obj.kind in ("illustrated", "outreach", "fiction"):
            return format_html(
                '<a href="/review/site/{}/library/{}/?revision={}">Preview</a>',
                obj.language,
                obj.slug,
                obj.pk,
            )
        if obj.condition == "copd":
            return format_html(
                '<a href="{}">Preview</a>',
                reverse("copd-preview", args=[obj.language, obj.pk]),
            )

    def get_fieldsets(self, request, obj=None):
        return [
            (
                "Edition",
                {
                    "fields": (
                        "slug",
                        ("language", "kind"),
                        ("condition", "audience"),
                        "layout",
                        ("position", "featured"),
                        "title",
                        "summary",
                        "overview",
                    )
                },
            ),
            (
                "Illustrated guides and stories",
                {
                    "classes": ("collapse",),
                    "fields": (
                        "second_condition",
                        "reading",
                        "release_checks",
                        "reader_verified",
                    ),
                },
            ),
            (
                "Clinical sections",
                {
                    "classes": ("collapse",),
                    "fields": (
                        "symptoms",
                        "causes",
                        "risks",
                        "prevention",
                        "diagnosis",
                        "investigations",
                        "treatment",
                        "medicines",
                        "nutrition",
                        "activity",
                        "monitoring",
                        "complications",
                        "daily",
                        "discharge",
                        "followup",
                        "help",
                        "family",
                        "faq",
                    ),
                },
            ),
            (
                "Media and playlist",
                {
                    "classes": ("collapse",),
                    "fields": (
                        "file",
                        "attachment",
                        "picture",
                        "alt_text",
                        "caption",
                        "playlist",
                        "subtitles",
                        "duration",
                        "rights",
                    ),
                },
            ),
            (
                "Search",
                {"classes": ("collapse",), "fields": ("seo_title", "seo_description")},
            ),
            (
                "Review",
                {
                    "fields": (
                        "sources",
                        "review_due",
                        "review_note",
                        "version",
                        "editor",
                        "state",
                        "reviewer",
                        "reviewed",
                        "published",
                    )
                },
            ),
        ]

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
            if k == "revise"
            or (
                k in TRANSITIONS
                and request.user.has_perm("hub." + TRANSITIONS[k][0] + "_edition")
            )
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
        if obj.position is None:
            obj.position = 100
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
        if change and any(
            f in form.changed_data
            for f in (
                "reading",
                "overview",
                "second_condition",
                "condition",
                "kind",
                "rights",
            )
        ):
            obj.reader_verified = False
            obj.release_checks = ""
        if (
            obj.kind in ("illustrated", "outreach")
            and obj.file
            and not obj.file._committed
        ):
            from .book import index_document

            obj.reading = index_document(obj.file, obj.kind)
            obj.reader_verified = False
            obj.release_checks = ""
        obj.editor = request.user
        obj.save()
        Review.objects.create(edition=obj, actor=request.user, action="edited")


class Blocks(admin.StackedInline):
    model = LearningBlock
    extra = 0
    verbose_name_plural = "Learning blocks · Arrange by position within a section. Use Contact on the warning sheet for emergency number, facility, ambulance and local contact. Record who verified each and when."
    fields = (("position", "kind", "symbol"), "heading", "body", "link", "verification")

    def has_view_permission(self, request, obj=None):
        return request.user.has_perm("hub.view_edition")

    def has_change_permission(self, request, obj=None):
        if not obj:
            return request.user.has_perm("hub.add_edition")
        return (
            obj.state in ("draft", "returned")
            and request.user.has_perm("hub.change_edition")
            and (not translator(request.user) or obj.language == "ne")
        )

    has_add_permission = has_delete_permission = has_change_permission


Library.inlines = [Blocks]


class PhotoActions(ActionForm):
    slot = forms.ChoiceField(label="Placement", required=False, choices=placements)
    first_position = forms.IntegerField(
        label="Start order at", required=False, min_value=0, max_value=32767
    )


@admin.register(Photograph)
class GalleryAdmin(admin.ModelAdmin):
    form = PhotoForm
    fieldsets = (
        (
            "Upload and placement",
            {
                "fields": (
                    "source_file",
                    "thumbnail",
                    "placement",
                    "position",
                    "in_gallery",
                    "category",
                    "topic",
                    "programme",
                    "destination",
                    "page_links",
                )
            },
        ),
        ("English", {"fields": ("title", "alt", "caption", "note")}),
        ("नेपाली", {"fields": ("title_ne", "alt_ne", "caption_ne", "note_ne")}),
        (
            "Source and permission",
            {
                "fields": (
                    "source",
                    "credit",
                    "location",
                    "taken",
                    "permission",
                    "consent",
                    "evidence",
                )
            },
        ),
        (
            "Publication",
            {
                "description": "Save the record, then select it in Photographs to approve and publish. Check the linked pages after release.",
                "fields": (
                    "starts",
                    "expires",
                    "approved",
                    "archived",
                    "release_status",
                ),
            },
        ),
        (
            "Crop focus (%)",
            {
                "classes": ("collapse",),
                "fields": (
                    ("desktop_x", "desktop_y"),
                    ("mobile_x", "mobile_y"),
                ),
            },
        ),
    )
    list_display = (
        "thumbnail",
        "title",
        "release_status",
        "page_links",
        "placement",
        "position",
        "consent",
        "permission",
        "approved",
        "archived",
        "starts",
        "expires",
    )
    list_filter = (
        "placement",
        "topic",
        "consent",
        "approved",
        "publication_hold",
        "permission",
        "archived",
        "category",
        "in_gallery",
    )
    search_fields = ("title", "title_ne", "credit", "location")
    readonly_fields = (
        "thumbnail",
        "approved",
        "archived",
        "release_status",
        "page_links",
    )
    action_form = PhotoActions
    actions = (
        "approve",
        "publish",
        "unpublish",
        "archive",
        "restore",
        "include_gallery",
        "place",
        "reorder",
    )

    @admin.display(description="Website pages")
    def page_links(self, obj):
        if not obj or not obj.pk:
            return "Links appear after saving."
        if not obj.placement and not obj.in_gallery:
            return "Attachment only"
        path = section_path(obj.placement)
        return format_html(
            '<a href="/en/{}" target="_blank" rel="noopener">English</a> · '
            '<a href="/ne/{}" lang="ne" target="_blank" rel="noopener">नेपाली</a>',
            path,
            path,
        )

    @admin.display(description="Publication status")
    def release_status(self, obj):
        if not obj or not obj.pk:
            return "Save a private draft first."
        reasons = obj.release_blockers()
        if reasons:
            return "; ".join(reasons)
        if not obj.approved:
            return "Ready for approval"
        return "Approved, not published" if obj.publication_hold else "Released"

    @transaction.atomic
    def _apply(self, request, queryset, operation, **changes):
        if not self.has_change_permission(request):
            raise PermissionDenied
        changed = 0
        for photo in queryset.select_for_update().order_by("position", "pk"):
            if not self.has_change_permission(request, photo):
                raise PermissionDenied
            reasons = []
            if operation in ("approve", "publish"):
                reasons = photo.release_blockers()
                if operation == "publish" and not photo.approved:
                    reasons.append("Approval required")
                if operation == "approve" and photo.approved:
                    continue
            elif operation == "restore":
                if not photo.archived:
                    continue
                if photo.consent == "withdrawn":
                    reasons.append("Consent withdrawn")
            if reasons:
                self.message_user(
                    request, f"#{photo.pk}: {'; '.join(reasons)}", messages.WARNING
                )
                continue
            updates = changes.copy()
            if operation == "reorder":
                updates["position"] += changed
            if operation != "reorder" and all(
                getattr(photo, key) == value for key, value in updates.items()
            ):
                continue
            Photograph.objects.filter(pk=photo.pk).update(**updates)
            self.log_change(request, photo, f"{operation}: {updates}")
            changed += 1
        self.message_user(request, f"Photographs updated: {changed}")

    @admin.action(
        description="Approve eligible photos without publishing", permissions=["change"]
    )
    def approve(self, request, queryset):
        self._apply(request, queryset, "approve", approved=True, publication_hold=True)

    @admin.action(
        description="Publish eligible approved photos", permissions=["change"]
    )
    def publish(self, request, queryset):
        self._apply(request, queryset, "publish", publication_hold=False)

    @admin.action(description="Unpublish and retain approval", permissions=["change"])
    def unpublish(self, request, queryset):
        self._apply(request, queryset, "unpublish", publication_hold=True)

    @admin.action(
        description="Archive and unpublish photographs", permissions=["change"]
    )
    def archive(self, request, queryset):
        self._apply(
            request,
            queryset,
            "archive",
            archived=True,
            approved=False,
            publication_hold=True,
        )

    @admin.action(
        description="Restore archived photos as private drafts", permissions=["change"]
    )
    def restore(self, request, queryset):
        self._apply(
            request,
            queryset,
            "restore",
            archived=False,
            approved=False,
            publication_hold=True,
        )

    @admin.action(description="Include in gallery", permissions=["change"])
    def include_gallery(self, request, queryset):
        self._apply(request, queryset, "include gallery", in_gallery=True)

    @admin.action(
        description="Assign placement using Placement field", permissions=["change"]
    )
    def place(self, request, queryset):
        slot = request.POST.get("slot", "").strip()
        choices = {value for value, _ in placements() if value}
        if slot not in choices:
            self.message_user(
                request,
                "Choose a placement: " + ", ".join(sorted(choices)),
                messages.ERROR,
            )
            return
        self._apply(request, queryset, "place", placement=slot)

    @admin.action(
        description="Renumber in current display order", permissions=["change"]
    )
    def reorder(self, request, queryset):
        start = request.POST.get("first_position", "")
        if (
            not start.isdecimal()
            or len(start) > 5
            or int(start) + queryset.count() > 32768
        ):
            self.message_user(
                request, "Enter a starting order that fits 0–32767.", messages.ERROR
            )
            return
        self._apply(request, queryset, "reorder", position=int(start))

    def thumbnail(self, obj):
        if obj and obj.pk:
            return format_html(
                '<img width="120" src="/photos/{}/200.webp?preview=1" alt="{}">',
                obj.pk,
                obj.alt,
            )
        return "Save the private draft to preview."


@admin.register(Update)
class NewsAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "language",
        "status",
        "starts",
        "expires",
        "featured",
    )
    search_fields = ("title", "slug", "summary")
    list_filter = ("status", "language", "category", "featured")
    autocomplete_fields = ("picture", "programme")


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "programme",
        "date",
        "place",
        "confirmed",
        "registration_verified",
    )
    list_filter = ("confirmed", "online", "date")
    search_fields = ("title", "place")
