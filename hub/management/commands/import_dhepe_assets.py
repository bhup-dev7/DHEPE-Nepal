"""Import only curated, checksum-matched material from the supplied HCAN collection."""

import hashlib
import json
import stat
from collections import Counter
from datetime import timedelta
from pathlib import Path, PureWindowsPath
from zipfile import BadZipFile, ZipFile

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from PIL import Image

from hub.book import fiction, index_document, warm
from hub.catalog import CONDITIONS
from hub.models import Edition, Photograph, Review
from hub.photography import IMAGES, decode

ROOT = Path(__file__).resolve().parents[2]
GUIDES = {
    "COPD": ("copd", "सीओपीडी र श्वासप्रश्वास", "लक्षण, जाँच, इन्हेलरको प्रयोग र दैनिक हेरचाह।"),
    "Hypertension": (
        "hypertension",
        "उच्च रक्तचाप",
        "रक्तचाप नाप्ने तरिका, नतिजा र दैनिक हेरचाह।",
    ),
    "Diabetes": (
        "type-2-diabetes",
        "टाइप २ मधुमेह",
        "जाँचका नतिजा, खानपान र रगतको चिनीबारे जानकारी।",
    ),
    "CKD": (
        "chronic-kidney-disease",
        "दीर्घ मिर्गौला रोग",
        "मिर्गौलाको जाँच, रिपोर्ट र हेरचाहबारे जानकारी।",
    ),
    "Alcohol": (
        "alcohol-dependence",
        "रक्सीको लत र कलेजोको स्वास्थ्य",
        "रक्सीको लत, कलेजोमा असर र हेरचाहबारे जानकारी।",
    ),
}
POSTERS = (
    "फोक्सोको स्वास्थ्य जनचेतना अभियान",
    "भान्साको धुवाँ",
    "विश्वमा फोक्सोका रोगको असर",
    "फोक्सोका रोगका जोखिम कारक",
    "कर्णालीमा श्वासप्रश्वाससम्बन्धी अध्ययन",
    "शारीरिक सक्रियता",
    "नेपालमा सीओपीडीको अवस्था",
    "विश्वमा सीओपीडीको असर",
)
MAX = 450 * 1024 * 1024


def members(root):
    total = 0
    for p in sorted(root.rglob("*")):
        if p.is_symlink() or not p.resolve().is_relative_to(root):
            raise CommandError("Unsafe source path.")
        if not p.is_file():
            continue
        if p.suffix.lower() == ".zip":
            with ZipFile(p) as z:
                if len(z.infolist()) > 2500:
                    raise CommandError("Too many archive entries.")
                for f in z.infolist():
                    name = PureWindowsPath(f.filename)
                    total += f.file_size
                    if (
                        name.anchor
                        or ".." in name.parts
                        or ":" in f.filename
                        or stat.S_ISLNK(f.external_attr >> 16)
                        or f.flag_bits & 1
                        or f.file_size > MAX
                        or total > 4 * 1024**3
                        or f.file_size > max(1024**2, f.compress_size * 150)
                    ):
                        raise CommandError("Unsafe archive member or size.")
                    if not f.is_dir():
                        with z.open(f) as file:
                            yield name.name, file
        elif p.suffix.lower() in IMAGES | {".pdf", ".mov", ".mp4"}:
            if p.stat().st_size > MAX:
                raise CommandError("Oversized source.")
            with p.open("rb") as file:
                yield p.name, file


class Command(BaseCommand):
    help = "Inspect the supplied collection or import identified private drafts without changing existing work."

    def add_arguments(self, p):
        p.add_argument("--source", required=True, type=Path)
        mode = p.add_mutually_exclusive_group(required=True)
        mode.add_argument("--draft", action="store_true")
        mode.add_argument("--dry-run", action="store_true")
        mode.add_argument(
            "--stage-guides",
            action="store_true",
            help="Prepare private guide originals and reader cache without creating editions.",
        )
        p.add_argument("--editor")
        p.add_argument(
            "--photos-only",
            action="store_true",
            help="Import private photographic drafts only; never create editions or reviews.",
        )
        p.add_argument(
            "--warm-images",
            action="store_true",
            help="Prepare private responsive renditions after a draft import.",
        )

    def handle(self, *args, **opts):
        root = opts["source"].resolve()
        if not root.is_dir():
            raise CommandError(
                "Choose the directory containing original archives and PDFs."
            )
        self.write = opts["draft"]
        self.stage = opts["stage_guides"]
        if self.stage and opts["photos_only"]:
            raise CommandError("Choose either guide staging or photo import.")
        self.stats: Counter[str] = Counter()
        if self.write and not opts["photos_only"]:
            editors = User.objects.filter(
                is_active=True, is_staff=True, groups__name="Content Editor"
            )
            self.editor = (
                User.objects.filter(
                    username=opts["editor"], is_staff=True, is_active=True
                ).first()
                if opts["editor"]
                else editors.first()
                if editors.count() == 1
                else None
            )
            if (
                not self.editor
                or not self.editor.has_perm("hub.add_edition")
                or self.editor.groups.filter(name="Translation Editor").exists()
            ):
                raise CommandError(
                    "Specify --editor with an active bilingual Content Editor username."
                )
        photos = json.loads((ROOT / "photo_selection.json").read_text(encoding="utf-8"))
        docs = json.loads((ROOT / "education_sources.json").read_text(encoding="utf-8"))
        seen = set()
        try:
            for n, (name, f) in enumerate(members(root), 1):
                ext = Path(name).suffix.lower()
                if ext not in IMAGES | {".mp4", ".mov", ".pdf"}:
                    self.stats["unsupported"] += 1
                    self.stdout.write(f"Excluded {name}")
                    continue
                if n % 20 == 0:
                    self.stdout.write(f"Checked {n} entries")
                self.stats[ext] += 1
                if ext in (".mp4", ".mov"):
                    header = f.read(16)
                    if b"ftyp" not in header:
                        raise CommandError("Invalid video header.")
                    h = hashlib.sha256(header)
                    for part in iter(lambda: f.read(1024**2), b""):
                        h.update(part)
                    self.stdout.write(f"Inventory only {name} {h.hexdigest()[:12]}")
                    continue
                data = f.read(64 * 1024**2 + 1)
                if len(data) > 64 * 1024**2:
                    raise CommandError("Image or PDF exceeds processing limit.")
                digest = hashlib.sha256(data).hexdigest()
                if digest in seen:
                    self.stats["duplicate"] += 1
                    continue
                seen.add(digest)
                if self.stage:
                    if docs.get(digest) in GUIDES:
                        self.education(digest, name, data, docs[digest])
                elif digest in photos:
                    self.photo(digest, name, data, photos[digest])
                elif digest in docs:
                    if not opts["photos_only"]:
                        self.education(digest, name, data, docs[digest])
                else:
                    self.stats["unselected"] += 1
        except (
            BadZipFile,
            ValueError,
            OSError,
            ValidationError,
            Image.DecompressionBombError,
        ) as exc:
            raise CommandError(
                f"Stopped near {name if 'name' in locals() else 'source'}: {exc}"
            ) from exc
        expected = set(photos) if opts["photos_only"] else set(photos) | set(docs)
        if self.stage:
            expected = {key for key, code in docs.items() if code in GUIDES}
        missing = expected - seen
        if missing:
            self.stderr.write(
                f"{len(missing)} expected source files not found. Only matching files can be imported."
            )
        if self.write and opts["warm_images"]:
            from hub.photography import rendition

            for asset in Photograph.objects.filter(
                original_hash__in=seen.intersection(photos), archived=False
            ).exclude(consent="withdrawn"):
                for width in (320, 480, 640, 960, 1280, 1600):
                    for fmt in ("webp", "jpeg", "avif"):
                        rendition(asset, width, fmt)
                self.stdout.write(f"Responsive sizes ready for photo {asset.pk}")
        self.stdout.write(json.dumps(dict(self.stats), sort_keys=True))
        if self.stage:
            self.stdout.write(
                "Private guides staged. No editions or approvals created."
            )
            return
        self.stdout.write(
            "Draft import finished." if self.write else "Dry run only. No writes."
        )

    def photo(self, digest, name, data, fields):
        if Photograph.objects.filter(original_hash=digest).exists():
            self.stats["existing"] += 1
            return
        jpg = decode(data, Path(name).suffix.lower())
        if Photograph.objects.filter(digest=hashlib.sha256(jpg).hexdigest()).exists():
            self.stats["existing"] += 1
            return
        obj = Photograph(
            original_hash=digest,
            source_file=ContentFile(jpg, name="image.jpg"),
            source=name,
            credit="HCAN",
            in_gallery=True,
            **fields,
        )
        obj.full_clean()
        if self.write:
            obj.save()
        self.stats["photographs"] += 1
        self.stdout.write(f"{name} → {obj.placement}")

    def education(self, digest, name, data, code):
        if code == "Patient":
            for cond, (title, story) in zip(CONDITIONS, fiction(data), strict=True):
                self.add(
                    digest,
                    name,
                    "fiction",
                    "story-" + cond,
                    cond,
                    CONDITIONS[cond][1],
                    story["character"],
                    story["opening"],
                    reading=story,
                )
            return
        if code in GUIDES:
            cond, title, summary = GUIDES[code]
            self.add(
                digest,
                name,
                "illustrated",
                "illustrated-" + cond,
                cond,
                title,
                summary,
                summary,
                data,
                second_condition="alcohol-related-liver-disease"
                if code == "Alcohol"
                else "",
                position=list(GUIDES).index(code) + 1,
            )
        else:
            pos = int(code[1:])
            self.add(
                digest,
                name,
                "outreach",
                f"lung-health-{pos}",
                "copd",
                POSTERS[pos],
                "फोक्सोको स्वास्थ्य जनचेतना अभियान",
                POSTERS[pos],
                data,
                position=pos + 1,
            )

    def add(
        self,
        digest,
        name,
        kind,
        slug,
        condition,
        title,
        summary,
        overview,
        data=None,
        **extra,
    ):
        if Edition.objects.filter(slug=slug, language="ne").exists():
            self.stats["existing"] += 1
            return
        obj = Edition(
            slug=slug,
            condition=condition,
            kind=kind,
            language="ne",
            title=title,
            summary=summary,
            overview=overview,
            source_hash=digest,
            review_due=timezone.localdate() + timedelta(days=180),
            sources="HCAN · " + name,
            **extra,
        )
        if data:
            obj.file = ContentFile(data, name=name)
            obj.rights = "Pending verification · HCAN"
            obj.reading = index_document(obj.file, kind)
            if kind == "illustrated" and len(obj.reading["panels"]) != 11:
                raise CommandError("Unexpected panel structure.")
        obj.review_note = ""
        obj.full_clean(exclude=["editor"])
        if kind == "illustrated" and (self.stage or self.write):
            # Reuse a verified private proof when an editor later imports the draft.
            path = f"education/{digest}/proof.pdf"
            if self.stage and not default_storage.exists(path):
                actual = default_storage.save(path, ContentFile(data))
                if actual != path:
                    default_storage.delete(actual)
            if default_storage.exists(path):
                with default_storage.open(path, "rb") as stream:
                    if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                        raise CommandError(f"Private proof differs for {slug}.")
                obj.file = path
            if self.stage:
                warm(obj)
                self.stats["staged_guides"] += 1
                self.stdout.write(f"{slug}: {len(obj.reading['panels'])} sections")
                return
        if self.write:
            obj.editor = self.editor
            with transaction.atomic():
                obj.save()
                Review.objects.create(
                    edition=obj, actor=self.editor, action="draft imported"
                )
                if obj.file:
                    warm(obj)
        self.stats[kind] += 1
        self.stdout.write(f"{slug} · {kind}")
