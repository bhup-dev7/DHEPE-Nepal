import uuid
from pathlib import Path

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models as m
from django.utils import timezone
from PIL import Image

from .catalog import AUDIENCES, CONDITIONS, FORMATS, LANG, SECTIONS, choices


def private_path(instance, name):
    return uuid.uuid4().hex + Path(name).suffix.lower()


def validate_upload(file):
    if file.size > 30 * 1024 * 1024:
        raise ValidationError("Maximum 30 MB")
    ext = Path(file.name).suffix.lower()
    head = file.read(16)
    file.seek(0)
    if ext in (".jpg", ".png"):
        try:
            im = Image.open(file)
            if (
                im.format != {".jpg": "JPEG", ".png": "PNG"}[ext]
                or im.width * im.height > 16000000
            ):
                raise ValueError
            im.verify()
        except Exception as e:
            raise ValidationError("Invalid image") from e
        finally:
            file.seek(0)
    elif not (
        (ext == ".pdf" and head.startswith(b"%PDF-"))
        or (ext == ".mp4" and head[4:8] == b"ftyp")
        or (
            ext == ".mp3"
            and (
                head.startswith(b"ID3")
                or head[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2")
            )
        )
    ):
        raise ValidationError("Expected PDF, MP3, MP4, JPG or PNG")


class Edition(m.Model):
    class Meta:
        constraints = [
            m.UniqueConstraint(
                fields=["slug", "language", "version"], name="unique_revision"
            ),
            m.UniqueConstraint(
                fields=["slug", "language"],
                condition=m.Q(state="published"),
                name="one_live",
            ),
        ]
        indexes = [m.Index(fields=["language", "state", "condition"])]
        permissions = [
            ("review_edition", "Clinically review"),
            ("publish_edition", "Release approved work"),
        ]

    slug = m.SlugField(
        help_text="Use the same key for both languages. Use the condition slug for a condition page."
    )
    language = m.CharField(max_length=2, choices=LANG)
    version = m.PositiveIntegerField(default=1, editable=False)
    kind = m.CharField(
        max_length=20, choices=[("condition", "Condition page")] + choices(FORMATS)
    )
    condition = m.CharField(max_length=50, choices=choices(CONDITIONS), blank=True)
    audience = m.CharField(max_length=30, choices=choices(AUDIENCES), blank=True)
    title = m.CharField(max_length=180)
    summary = m.TextField(max_length=500)
    for section, label in SECTIONS.items():
        locals()[section] = m.TextField(label[0], blank=section != "overview")
    sources = m.TextField("References and further reading")
    file = m.FileField(upload_to=private_path, validators=[validate_upload], blank=True)
    featured = m.BooleanField(default=False)
    editor = m.ForeignKey(
        User, on_delete=m.PROTECT, related_name="drafts", editable=False
    )
    reviewer = m.ForeignKey(User, on_delete=m.PROTECT, null=True, editable=False)
    reviewer_name = m.CharField(max_length=200, editable=False)
    reviewed = m.DateField(null=True, editable=False)
    published = m.DateField(null=True, editable=False)
    review_due = m.DateField()
    state = m.CharField(max_length=20, default="draft", editable=False)
    review_note = m.TextField(blank=True)

    def __str__(self):
        return f"{self.title} ({self.language} v{self.version})"

    def clean(self):
        if self.review_due and self.review_due <= timezone.localdate():
            raise ValidationError("Set a future review date.")
        if self.kind == "condition" and (
            not self.condition or self.slug != self.condition
        ):
            raise ValidationError("Match condition and slug.")
        if self.kind != "condition" and self.slug in CONDITIONS:
            raise ValidationError("Reserved condition slug.")
        allowed = {
            "video": [".mp4"],
            "audio": [".mp3"],
            "pdf": [".pdf"],
            "graphic": [".jpg", ".png"],
        }
        if self.kind in allowed and (
            not self.file
            or Path(self.file.name).suffix.lower() not in allowed[self.kind]
        ):
            raise ValidationError("Attach the matching media file.")

    @classmethod
    def live(cls):
        return cls.objects.filter(
            state="published", review_due__gt=timezone.localdate()
        ).order_by("-published", "-pk")


class Review(m.Model):
    edition = m.ForeignKey(Edition, on_delete=m.PROTECT)
    actor = m.ForeignKey(User, on_delete=m.PROTECT)
    action = m.CharField(max_length=30)
    note = m.TextField(blank=True)
    at = m.DateTimeField(auto_now_add=True)


class Facility(m.Model):
    name = m.CharField(max_length=150)
    language = m.CharField(max_length=2, choices=LANG)
    facility_type = m.CharField(max_length=100)
    address = m.CharField(max_length=250)
    district = m.CharField(max_length=80, db_index=True)
    province = m.CharField(max_length=80)
    phone = m.CharField(max_length=40, blank=True)
    website = m.URLField(blank=True)
    services = m.TextField()
    hours = m.CharField(max_length=180, blank=True)
    verified = m.BooleanField(default=False)
    evidence = m.TextField(blank=True)
    updated = m.DateField(auto_now=True)

    def clean(self):
        if self.verified and not self.evidence.strip():
            raise ValidationError("Document verification first.")

    def __str__(self):
        return self.name


class Programme(m.Model):
    slug = m.SlugField()
    language = m.CharField(max_length=2, choices=LANG)
    title = m.CharField(max_length=160)
    objective = m.TextField()
    beneficiaries = m.TextField()
    activities = m.TextField()
    participation = m.TextField()
    status = m.CharField(
        max_length=20,
        choices=[
            (x, x.title())
            for x in ("proposed", "planned", "pilot", "active", "completed")
        ],
        default="proposed",
    )

    class Meta:
        unique_together = ("slug", "language")

    def __str__(self):
        return self.title


class Event(m.Model):
    programme = m.ForeignKey(Programme, on_delete=m.PROTECT)
    title = m.CharField(max_length=180)
    place = m.CharField(max_length=160)
    date = m.DateField()
    confirmed = m.BooleanField(default=False)


class Message(m.Model):
    category = m.CharField(
        max_length=20, choices=[("feedback", "Feedback"), ("enquiry", "Enquiry")]
    )
    topic = m.CharField(max_length=150, blank=True)
    email = m.EmailField(blank=True)
    message = m.TextField(max_length=1500)
    consent = m.BooleanField()
    received = m.DateTimeField(auto_now_add=True)
    resolved = m.BooleanField(default=False)

    def __str__(self):
        return f"{self.category} #{self.pk}"


class Setting(m.Model):
    language = m.CharField(max_length=2, choices=LANG, unique=True)
    notice = m.CharField(max_length=180, blank=True)
    contact = m.EmailField(default="info@hcan.org.np")
