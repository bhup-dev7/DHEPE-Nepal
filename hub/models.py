import uuid
from pathlib import Path

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models as m
from django.utils import timezone
from PIL import Image

from .catalog import AUDIENCES, CONDITIONS, ENQUIRIES, FORMATS, LANG, SECTIONS, choices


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


def validate_captions(file):
    if file.size > 250000 or not file.name.lower().endswith(".vtt"):
        raise ValidationError("Provide UTF-8 WebVTT captions up to 250 KB.")
    try:
        text = file.read().decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValidationError("Expected UTF-8 captions.") from error
    finally:
        file.seek(0)
    if not text.startswith("WEBVTT") or "-->" not in text:
        raise ValidationError("Provide UTF-8 WebVTT captions up to 250 KB.")
    file.seek(0)


class Edition(m.Model):
    second_condition = m.CharField(
        max_length=50, choices=choices(CONDITIONS), blank=True
    )
    source_hash = m.CharField(max_length=64, blank=True, editable=False, db_index=True)
    reading = m.JSONField(
        default=dict,
        blank=True,
        help_text="Reader pages and section text, or fictional story segments. Check the exact source and Unicode before release.",
    )
    release_checks = m.TextField(
        blank=True,
        help_text="Private record of rights, accessibility, local contacts and final artwork checks. For fiction, record the patient reading test. Do not identify patients.",
    )
    reader_verified = m.BooleanField(
        default=False,
        help_text="I checked the text, final public file, permission and reading test where required. No draft marks or reviewer pages.",
    )

    layout = m.CharField(
        max_length=20,
        blank=True,
        choices=[
            ("paper", "Learning paper"),
            ("urgent", "Warning signs"),
            ("leaflet", "Six-panel leaflet"),
            ("module", "Module introduction"),
        ],
    )
    position = m.PositiveSmallIntegerField(default=100, blank=True)
    playlist = m.CharField(
        max_length=100,
        blank=True,
        help_text="Same playlist name groups videos. Position sets the playback order.",
    )
    picture = m.ImageField(
        upload_to=private_path,
        blank=True,
        validators=[validate_upload],
        help_text="JPG or PNG. Paper image or video poster.",
    )
    alt_text = m.CharField(max_length=260, blank=True)
    caption = m.CharField(max_length=260, blank=True)
    subtitles = m.FileField(
        upload_to=private_path, blank=True, validators=[validate_captions]
    )
    duration = m.CharField(
        max_length=30, blank=True, help_text="Display duration, e.g. 02:30"
    )
    rights = m.TextField(
        blank=True,
        help_text="Private media source, consent and licence evidence. Required for new COPD uploads.",
    )
    updated = m.DateTimeField(auto_now=True)
    seo_title = m.CharField(max_length=150, blank=True)
    seo_description = m.CharField(max_length=300, blank=True)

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
        from .book import KINDS, SOURCES, validate_reading

        if self.source_hash in SOURCES and self.kind not in KINDS:
            raise ValidationError(
                "Keep imported material in its reviewed reader format."
            )
        if (
            self.file
            and not self.file._committed
            and self.file.name.lower().endswith(".pdf")
        ):
            import hashlib

            self.file.seek(0)
            fingerprint = hashlib.file_digest(self.file, "sha256").hexdigest()
            self.file.seek(0)
            code = SOURCES.get(fingerprint)
            if code == "Patient":
                raise ValidationError(
                    "Never attach the story manuscript. Import the text-only drafts."
                )
            if code and self.kind not in KINDS:
                raise ValidationError("Import the source as a private reader edition.")
        if self.kind in ("illustrated", "fiction", "outreach"):
            validate_reading(self)
        if self.picture and not self.alt_text.strip():
            raise ValidationError("Describe the image for screen readers.")
        if (
            self.condition == "copd"
            and (self.picture or self.file or self.subtitles)
            and not self.rights.strip()
        ):
            raise ValidationError(
                "Record consent and publication rights for COPD uploads."
            )
        if self.layout and self.condition != "copd":
            raise ValidationError("This layout is reserved for COPD.")
        if self.layout == "urgent" and self.slug != "copd-flare-ups":
            raise ValidationError("Use copd-flare-ups for the shared emergency sheet.")
        if self.layout in ("urgent", "paper", "leaflet") and self.kind not in (
            "guide",
            "handout",
            "professional",
            "article",
            "pdf",
        ):
            raise ValidationError("Choose a written format for learning papers.")
        if self.layout == "module" and self.kind != "condition":
            raise ValidationError("Use condition format for the introduction.")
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
    def ready_leaflets(cls):
        """Never serve a composite without the same-language sources it renders."""
        dependencies = cls.objects.filter(
            language=m.OuterRef("language"),
            condition="copd",
            state="published",
            review_due__gt=timezone.localdate(),
        )
        ready = cls.objects.filter(layout="leaflet")
        for slug, kind in (
            ("copd-risks", "risk"),
            ("copd-daily-care", "action"),
            ("copd-caregiver", "tip"),
        ):
            ready = ready.filter(
                m.Exists(dependencies.filter(slug=slug, blocks__kind=kind))
            )
        contacts = (
            LearningBlock.objects.filter(edition_id=m.OuterRef("pk"), kind="contact")
            .exclude(verification="")
            .exclude(body="")
        )
        return ready.filter(
            m.Exists(
                dependencies.filter(slug="copd-flare-ups", layout="urgent").filter(
                    m.Exists(contacts)
                )
            )
        )

    @classmethod
    def live(cls):
        return (
            cls.objects.filter(state="published", review_due__gt=timezone.localdate())
            .exclude(
                m.Q(kind__in=("illustrated", "outreach", "fiction"))
                & (m.Q(reader_verified=False) | m.Q(release_checks=""))
            )
            .filter(
                ~m.Q(layout="leaflet") | m.Q(pk__in=cls.ready_leaflets().values("pk"))
            )
            .order_by("-published", "-pk")
        )


class Review(m.Model):
    edition = m.ForeignKey(Edition, on_delete=m.PROTECT)
    actor = m.ForeignKey(User, on_delete=m.PROTECT)
    action = m.CharField(max_length=30)
    note = m.TextField(blank=True)
    at = m.DateTimeField(auto_now_add=True)


class Facility(m.Model):
    municipality = m.CharField(max_length=100, blank=True)
    ward = m.CharField(max_length=20, blank=True)
    access = m.TextField(blank=True)
    referral = m.TextField(blank=True)
    directions = m.URLField(
        blank=True, help_text="Only a verified HTTPS directions link."
    )
    verified_on = m.DateField(null=True, blank=True)
    expires = m.DateField(null=True, blank=True)

    @classmethod
    def listed(cls):
        return (
            cls.objects.filter(verified=True)
            .exclude(evidence="")
            .filter(m.Q(expires__isnull=True) | m.Q(expires__gt=timezone.localdate()))
            .filter(
                m.Q(verified_on__isnull=True)
                | m.Q(verified_on__lte=timezone.localdate())
            )
        )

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
        if self.directions and not self.directions.startswith("https://"):
            raise ValidationError("Use HTTPS for directions.")
        if self.expires and self.verified_on and self.expires <= self.verified_on:
            raise ValidationError("Check verification dates.")
        if self.verified and not self.evidence.strip():
            raise ValidationError("Document verification first.")

    def __str__(self):
        return self.name


class Programme(m.Model):
    background = m.TextField(blank=True)
    location = m.CharField(max_length=160, blank=True)
    timeline = m.CharField(max_length=160, blank=True)
    approach = m.TextField(blank=True)
    achievements = m.TextField(blank=True)
    evidence = m.URLField(blank=True)
    featured = m.BooleanField(default=False)

    def clean(self):
        if self.achievements and (
            not self.evidence.startswith("https://")
            or self.status in ("planned", "proposed")
        ):
            raise ValidationError(
                "Use a verified public source for achievements of an implemented programme."
            )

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
    details = m.TextField(blank=True)
    start_time = m.TimeField(blank=True, null=True)
    end_date = m.DateField(blank=True, null=True)
    registration = m.URLField(blank=True)
    registration_verified = m.BooleanField(default=False)
    online = m.BooleanField(default=False)

    def clean(self):
        if self.date and self.end_date and self.end_date < self.date:
            raise ValidationError("Check the end date.")
        if self.registration_verified and not self.registration.startswith("https://"):
            raise ValidationError("Verify the HTTPS registration address.")

    @property
    def past(self):
        return (self.end_date or self.date) < timezone.localdate()

    @property
    def starts_at(self):
        from datetime import datetime

        if self.start_time:
            return timezone.make_aware(datetime.combine(self.date, self.start_time))

    programme = m.ForeignKey(Programme, on_delete=m.PROTECT)
    title = m.CharField(max_length=180)
    place = m.CharField(max_length=160)
    date = m.DateField()
    confirmed = m.BooleanField(default=False)


class Message(m.Model):
    category = m.CharField(max_length=20, choices=choices(ENQUIRIES))
    topic = m.CharField(max_length=150, blank=True)
    email = m.EmailField(blank=True)
    message = m.TextField(max_length=1500)
    consent = m.BooleanField()
    received = m.DateTimeField(auto_now_add=True)
    resolved = m.BooleanField(default=False)

    def __str__(self):
        return f"{self.category} #{self.pk}"


class Setting(m.Model):
    lead_condition = m.CharField(max_length=50, choices=choices(CONDITIONS), blank=True)
    hide_programmes = m.BooleanField(default=False)
    hide_updates = m.BooleanField(default=False)
    hide_videos = m.BooleanField(default=False)
    hide_community = m.BooleanField(default=False)
    home_intro = m.TextField(
        blank=True,
        max_length=220,
        help_text="Optional home introduction. Leave blank for the original copy.",
    )
    community_intro = m.TextField(blank=True, max_length=500)
    patient_intro = m.TextField(blank=True, max_length=500)
    language = m.CharField(max_length=2, choices=LANG, unique=True)
    notice = m.CharField(max_length=180, blank=True)
    contact = m.EmailField(default="info@hcan.org.np")


class LearningBlock(m.Model):
    """A part of an edition. It has no independent publication state."""

    edition = m.ForeignKey(Edition, on_delete=m.CASCADE, related_name="blocks")
    position = m.PositiveSmallIntegerField(default=10)
    kind = m.CharField(
        max_length=20,
        choices=[
            (x, x.title())
            for x in (
                "text",
                "steps",
                "action",
                "risk",
                "tip",
                "warning",
                "today",
                "faq",
                "glossary",
                "panel",
                "reference",
                "related",
                "contact",
                "question",
                "next",
            )
        ],
    )
    heading = m.CharField(max_length=220, blank=True)
    body = m.TextField(
        blank=True,
        help_text="One point per line. For related topics use the condition slug. For contacts enter the confirmed value.",
    )
    symbol = m.CharField(
        max_length=30,
        blank=True,
        choices=[
            (k, k)
            for k in "CigaretteOff CookingPot Footprints Salad Syringe Droplets Cigarette HardHat Factory Wind House Activity HeartPulse ClipboardList Flame Stethoscope Hospital Users CalendarDays".split()
        ],
    )
    link = m.URLField(blank=True, help_text="Source link. Only HTTPS.")
    verification = m.TextField(
        blank=True,
        help_text="Private evidence, verifier and confirmation date. Required for contacts.",
    )

    class Meta:
        ordering = ["position", "pk"]

    def clean(self):
        if self.kind == "contact" and self.edition.layout != "urgent":
            raise ValidationError("Add contacts to the shared warning sheet.")
        if self.kind == "contact" and (
            not self.verification.strip()
            or not self.body.strip()
            or not self.heading.strip()
        ):
            raise ValidationError(
                "Supply a verified contact, label and private verification evidence."
            )
        if self.link and not self.link.startswith("https://"):
            raise ValidationError("HTTPS only.")
        if self.kind == "related" and (
            self.body not in CONDITIONS or self.body == "copd"
        ):
            if (
                not self.body
                or self.body == self.edition.slug
                or not Edition.objects.filter(
                    slug=self.body, condition="copd", language=self.edition.language
                ).exists()
            ):
                raise ValidationError(
                    "Use the slug of a different condition or an existing same-language COPD resource."
                )
        if self.kind == "reference" and not self.link:
            raise ValidationError("A source URL is required.")
        if self.kind == "panel" and not 1 <= self.position <= 6:
            raise ValidationError("Panel number must be 1 through 6.")

    def __str__(self):
        return self.heading or self.kind


class Photograph(m.Model):
    """Private original. Public access always rechecks the current release."""

    source_file = m.ImageField(upload_to=private_path, validators=[validate_upload])
    original_hash = m.CharField(
        max_length=64, default=None, null=True, editable=False, unique=True
    )
    category = m.CharField(
        max_length=24,
        blank=True,
        choices=[
            ("screening", "Community screening"),
            ("breathing", "Respiratory health"),
            ("counselling", "Patient counselling"),
            ("education", "Health education"),
            ("training", "Training"),
            ("outreach", "Outreach"),
            ("support", "Facility support"),
            ("team", "HCAN team"),
            ("rural", "Rural Nepal"),
        ],
    )
    in_gallery = m.BooleanField(
        default=False,
        help_text="Include this authorised photograph in the community gallery as well as its main placement.",
    )
    pixel_width = m.PositiveIntegerField(default=0, editable=False)
    pixel_height = m.PositiveIntegerField(default=0, editable=False)
    digest = m.CharField(max_length=64, unique=True, editable=False)
    title = m.CharField(max_length=160)
    title_ne = m.CharField(max_length=180)
    alt = m.CharField(max_length=300)
    alt_ne = m.CharField(max_length=300)
    caption = m.TextField(blank=True, max_length=380)
    caption_ne = m.TextField(blank=True, max_length=380)
    note = m.TextField(blank=True, max_length=500)
    note_ne = m.TextField(blank=True, max_length=500)
    programme = m.ForeignKey(Programme, on_delete=m.SET_NULL, null=True, blank=True)
    topic = m.CharField(max_length=50, choices=choices(CONDITIONS), blank=True)
    placement = m.SlugField(
        blank=True,
        help_text="Use hero, community, menu, gallery, a page slug or a condition slug. Blank for an attachment only.",
    )
    destination = m.SlugField(
        blank=True, help_text="For a hero feature, use a page slug or condition slug."
    )
    source = m.CharField(max_length=300)
    location = m.CharField(max_length=180, blank=True)
    taken = m.DateField(blank=True, null=True)
    credit = m.CharField(max_length=160)
    permission = m.BooleanField(default=False)
    consent = m.CharField(
        max_length=15,
        default="pending",
        choices=[
            ("pending", "Not checked"),
            ("verified", "Recorded consent"),
            ("exempt", "No identifiable people"),
            ("withdrawn", "Withdrawn"),
        ],
    )
    evidence = m.TextField(
        blank=True,
        help_text="Private reference to permission and consent records. No patient information.",
    )
    approved = m.BooleanField(default=False)
    publication_hold = m.BooleanField(default=False, editable=False)
    archived = m.BooleanField(default=False)
    starts = m.DateTimeField(default=timezone.now)
    expires = m.DateTimeField(null=True, blank=True)
    position = m.PositiveSmallIntegerField(default=10)
    for axis in ("desktop_x", "desktop_y", "mobile_x", "mobile_y"):
        locals()[axis] = m.PositiveSmallIntegerField(
            default=50, help_text="Focal point, 0 to 100 percent"
        )

    class Meta:
        ordering = ["position", "pk"]

    def __str__(self):
        return self.title

    @classmethod
    def available(cls):
        from django.db.models.functions import Trim

        now = timezone.now()
        return (
            cls.objects.filter(
                approved=True,
                publication_hold=False,
                permission=True,
                archived=False,
                consent__in=["verified", "exempt"],
                starts__lte=now,
            )
            .alias(release_reference=Trim("evidence"))
            .exclude(release_reference="")
            .filter(m.Q(expires__gt=now) | m.Q(expires__isnull=True))
        )

    def release_blockers(self):
        now = timezone.now()
        reasons = []
        if self.archived:
            reasons.append("Archived")
        if not self.permission:
            reasons.append("Publication permission missing")
        if self.consent == "withdrawn":
            reasons.append("Consent withdrawn")
        elif self.consent not in ("verified", "exempt"):
            reasons.append("Consent or documented exemption missing")
        if not self.evidence.strip():
            reasons.append("Evidence reference missing")
        if self.starts > now:
            reasons.append("Publication not started")
        if self.expires and self.expires <= now:
            reasons.append("Publication expired")
        if not self.source_file or not self.source_file.storage.exists(
            self.source_file.name
        ):
            reasons.append("Original file missing")
        return reasons

    def clean(self):
        import hashlib

        if self.expires and self.starts and self.expires <= self.starts:
            raise ValidationError("Expiry must follow the start.")
        if self.approved and (
            not self.permission
            or not self.evidence.strip()
            or self.consent not in ("verified", "exempt")
        ):
            self.approved = False
        if any(
            (getattr(self, a) or 0) > 100
            for a in ("desktop_x", "desktop_y", "mobile_x", "mobile_y")
        ):
            raise ValidationError("Use percentages from 0 to 100.")
        if self.destination:
            from .views import MAIN

            if self.destination not in MAIN and self.destination not in CONDITIONS:
                raise ValidationError("Choose a public page or condition slug.")
        if self.source_file and (not self.digest or not self.source_file._committed):
            if Path(self.source_file.name).suffix.lower() not in (".jpg", ".png"):
                raise ValidationError("Use a JPG or PNG.")
            h = hashlib.sha256()
            for chunk in self.source_file.chunks():
                h.update(chunk)
            self.source_file.seek(0)
            if self.digest and self.digest != h.hexdigest():
                raise ValidationError(
                    "Archive this photograph and add the replacement separately."
                )
            self.digest = h.hexdigest()
            self.pixel_width, self.pixel_height = (
                self.source_file.width,
                self.source_file.height,
            )
            if (
                Photograph.objects.exclude(pk=self.pk)
                .filter(digest=self.digest)
                .exists()
            ):
                raise ValidationError("Duplicate photograph.")

    def save(self, *args, **kwargs):
        self.clean()
        return super().save(*args, **kwargs)


class Update(m.Model):
    slug = m.SlugField()
    language = m.CharField(max_length=2, choices=LANG)
    category = m.CharField(
        max_length=10, choices=[("news", "News"), ("story", "Community story")]
    )
    title = m.CharField(max_length=180)
    summary = m.CharField(max_length=400)
    body = m.TextField(
        help_text="Non-clinical announcements only. Link approved teaching material below."
    )
    location = m.CharField(max_length=160, blank=True)
    programme = m.ForeignKey(Programme, null=True, blank=True, on_delete=m.SET_NULL)
    picture = m.ForeignKey(Photograph, null=True, blank=True, on_delete=m.SET_NULL)
    related = m.SlugField(blank=True, help_text="Public learning resource slug")
    featured = m.BooleanField(default=False)
    starts = m.DateTimeField(default=timezone.now)
    expires = m.DateTimeField(null=True, blank=True)
    consent_record = m.TextField(
        blank=True, help_text="Private reference only. Mandatory for stories."
    )
    status = m.CharField(
        max_length=12,
        default="draft",
        choices=[
            ("draft", "Draft"),
            ("released", "Released"),
            ("archived", "Archived"),
        ],
    )

    class Meta:
        unique_together = ("slug", "language")
        ordering = ["-featured", "-starts", "pk"]

    def __str__(self):
        return self.title

    def clean(self):
        if self.starts and self.expires and self.expires <= self.starts:
            raise ValidationError("Check the end date.")
        if self.programme_id and self.programme.language != self.language:
            raise ValidationError("Choose the same language.")
        if (
            self.category == "story"
            and self.status == "released"
            and not self.consent_record.strip()
        ):
            raise ValidationError("Record the consent reference.")

    @classmethod
    def live(cls):
        now = timezone.now()
        return (
            cls.objects.filter(status="released", starts__lte=now)
            .filter(m.Q(expires__isnull=True) | m.Q(expires__gt=now))
            .exclude(category="story", consent_record="")
            .filter(m.Q(picture=None) | m.Q(picture__in=Photograph.available()))
        )
