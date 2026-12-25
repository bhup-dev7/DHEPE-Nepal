"""Local PDF processing. No documents or rendering requests leave private storage."""

import hashlib
import json
import re
from io import BytesIO
from pathlib import Path
from threading import RLock

import pypdfium2 as pdf
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_safe
from PIL import Image, ImageOps

from .models import Edition

KINDS = ("illustrated", "outreach", "fiction")
# PDFium is not safe to call concurrently within one process.
LOCK = RLock()
# Measured gutters between the printed frames 14–266, 295–547 and 575–828 pt.
COLUMNS = ((0, 280), (280, 561), (561, 842))
STORIES = (
    (0, 145, 208, 274, 298),
    (0, 299, 362, 443, 482),
    (0, 482, 546, 641, 666),
    (1, 35, 98, 179, 204),
    (1, 204, 267, 363, 402),
    (1, 403, 466, 547, 586),
    (1, 586, 649, 730, 769),
)


def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()


def restore_spaces(text):
    # Only word lengths are stored for reviewed PDF boundaries. No story text.
    compact = text.replace(" ", "")
    key = hashlib.sha256(compact.encode()).hexdigest()
    widths = SPACING.get(key)
    if not widths or sum(widths) != len(compact):
        return text
    words, start = [], 0
    for length in widths:
        words.append(compact[start : start + length])
        start += length
    return " ".join(words)


SPACING = json.loads(
    Path(__file__).with_name("story_spacing.json").read_text(encoding="utf-8")
)
SOURCES = json.loads(
    Path(__file__).with_name("education_sources.json").read_text(encoding="utf-8")
)


def heading(text):
    title = re.sub(r"^[०-९]+\s+", "", text)
    for word in (
        "के हो",
        "के जाँच",
        "के खाने",
        "दीर्घ मिर्गौला",
        "कसलाई जोखिम",
        "रिपोर्ट बुझ्नुहोस्",
        "तरिकाले खाने",
        "कहिले चाहिन्छ",
        "धेरै बढ्दा",
        "तरिकाले नाप्ने",
        "चलाउने तरिका",
        "फेर्न सजिलो",
    ):
        title = title.replace(word.replace(" ", ""), word)
    return title


def fiction(data):
    """Only the two fiction pages are read. Never attach the source to an Edition."""
    with LOCK, pdf.PdfDocument(data) as doc:
        if len(doc) != 3:
            raise ValidationError("Unexpected story source.")
        out = []
        for pg, start, top, bottom, end in STORIES:
            page = doc[pg]
            text = page.get_textpage()

            def extract(left, right, y1, y2):
                return restore_spaces(
                    clean_text(text.get_text_bounded(left, 842 - y2, right, 842 - y1))
                )

            head = extract(48, 550, start, top - 21)
            title, sep, character = head.partition("काल्पनिक कथा")
            if not sep:
                raise ValidationError("Story heading not found.")
            story = {
                "character": character.strip(": "),
                "opening": extract(54, 216, top, bottom),
                "visit": extract(219, 381, top, bottom),
                "learning": extract(384, 544, top, bottom),
                "reminder": extract(48, 548, bottom + 1, end),
            }
            if not all(story.values()):
                raise ValidationError("Incomplete story")
            out.append((title.split(".", 1)[-1].strip(), story))
            text.close()
            page.close()
        return out


def validate_reading(obj):
    if obj.layout or obj.picture or obj.subtitles:
        raise ValidationError(
            "Reader editions use the main file only. Stories must be text-only."
        )
    if obj.kind == "fiction":
        if obj.file:
            raise ValidationError("Never attach story manuscripts or reviewer pages.")
        fields = ("character", "opening", "visit", "learning", "reminder")
        if not isinstance(obj.reading, dict) or any(
            not isinstance(obj.reading.get(k), str) or not obj.reading[k].strip()
            for k in fields
        ):
            raise ValidationError(
                "Supply character, opening, visit, learning and reminder in Reading."
            )
    else:
        if not obj.file:
            raise ValidationError("A private document is required.")
        if Path(obj.file.name).suffix.lower() not in (
            (".pdf",) if obj.kind == "illustrated" else (".jpg", ".png", ".pdf")
        ):
            raise ValidationError(
                "Use a PDF for a guide or a PDF, JPG or PNG for outreach."
            )
        if not obj.file._committed:
            obj.reading = index_document(obj.file, obj.kind)
        validate_index(obj)


def validate_index(obj):
    meta = obj.reading
    if (
        not isinstance(meta, dict)
        or not isinstance(meta.get("pages"), list)
        or not 1 <= len(meta["pages"]) <= 24
    ):
        raise ValidationError("Generate page previews first.")
    if not re.fullmatch("[a-f0-9]{64}", str(meta.get("hash", ""))):
        raise ValidationError("Invalid reader index.")
    if meta.get("format") not in ("image", "pdf") or any(
        not isinstance(pair, list)
        or len(pair) != 2
        or not all(type(d) is int and 0 < d <= 100000 for d in pair)
        for pair in meta["pages"]
    ):
        raise ValidationError("Check page sizes.")
    panels = meta.get("panels")
    if not isinstance(panels, list) or len(panels) > 72:
        raise ValidationError("Check reader panels.")
    if panels and (
        len(panels) != 11 or len(meta["pages"]) != 4 or obj.kind != "illustrated"
    ):
        raise ValidationError("Use the four-page, eleven-panel layout.")
    for j, panel in enumerate(panels):
        if (
            not isinstance(panel, dict)
            or not isinstance(panel.get("title"), str)
            or not isinstance(panel.get("text"), str)
            or panel.get("page") != (j + 1) // 3 + 1
        ):
            raise ValidationError("Check panel headings, text and order.")


def release_ready(obj):
    if not obj.reader_verified or not obj.release_checks.strip():
        return False
    try:
        validate_reading(obj)
        if obj.kind == "fiction":
            return True
        # Supplied clinical proofs are never distributable originals.
        if SOURCES.get(obj.reading["hash"]) in {
            "Patient",
            "Alcohol",
            "CKD",
            "Hypertension",
            "Diabetes",
            "COPD",
        }:
            return False
        if (
            not obj.rights.strip()
            or obj.rights.startswith("Pending")
            or not obj.file.storage.exists(obj.file.name)
        ):
            return False
        if obj.kind == "illustrated" and any(
            not x["text"].strip() or not x["title"].strip()
            for x in obj.reading["panels"]
        ):
            return False
        if not obj.reading["panels"] and not obj.overview.strip():
            return False
        with obj.file.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest() == obj.reading["hash"]
    except (OSError, ValidationError):
        return False


def render_page(data, fmt, i, width):
    if fmt == "image":
        with Image.open(BytesIO(data)) as image:
            if image.width * image.height > 16000000 or image.format not in (
                "JPEG",
                "PNG",
            ):
                raise ValidationError("Invalid poster.")
            return ImageOps.exif_transpose(image).convert("RGB")
    with LOCK, pdf.PdfDocument(data) as doc:
        page = doc[i]
        w, h = page.get_size()
        if not 0.45 <= w / h <= 2.5:
            raise ValidationError("Unsupported page dimensions.")
        return page.render(scale=width / w).to_pil().convert("RGB")


def index_document(file, kind):
    file.seek(0)
    data = file.read(30 * 1024 * 1024 + 1)
    file.seek(0)
    if len(data) > 30 * 1024 * 1024:
        raise ValidationError("Maximum file size 30 MB.")
    fmt = "pdf" if Path(file.name).suffix.lower() == ".pdf" else "image"
    meta: dict = {
        "hash": hashlib.sha256(data).hexdigest(),
        "format": fmt,
        "pages": [],
        "panels": [],
    }
    if fmt == "image":
        if kind != "outreach":
            raise ValidationError("Upload a PDF.")
        im = render_page(data, fmt, 0, 700)
        meta["pages"].append(list(im.size))
        return meta
    try:
        with LOCK, pdf.PdfDocument(data) as doc:
            if not 1 <= len(doc) <= 24:
                raise ValidationError("Provide 1–24 pages.")
            for i in range(len(doc)):
                page = doc[i]
                w, h = page.get_size()
                if not 0.45 <= w / h <= 2.5:
                    raise ValidationError("Unsupported page size.")
                meta["pages"].append([round(w), round(h)])
                text = page.get_textpage()
                if "for the clinical reviewer" in text.get_text_bounded().lower():
                    raise ValidationError("Reviewer pages must remain separate.")
                if (
                    kind == "illustrated"
                    and len(doc) == 4
                    and abs(w - 842) < 1
                    and abs(h - 595) < 1
                ):
                    for col, (left, right) in enumerate(COLUMNS):
                        if i == 0 and col == 0:
                            continue
                        title = clean_text(
                            text.get_text_bounded(left, h - 45, right, h)
                        )
                        body = clean_text(text.get_text_bounded(left, 0, right, h - 48))
                        meta["panels"].append(
                            dict(page=i + 1, title=heading(title), text=body)
                        )
                text.close()
                page.close()
            if len(meta["panels"]) != 11 or not all(s["title"] for s in meta["panels"]):
                meta["panels"] = []
    except pdf.PdfiumError as exc:
        raise ValidationError("Unreadable PDF.") from exc
    return meta


def derivative(item, part, number):
    """Cache only the bytes. Caller always checks edition access before this lookup."""
    meta = item.reading
    panels = meta["panels"]
    if part == "cover" and number != 1:
        raise Http404
    if (
        number < 1
        or number > len(panels if part == "panel" else meta["pages"])
        or part not in ("page", "panel", "thumb", "cover")
    ):
        raise Http404
    name = f"education/{meta['hash']}/{part}-{number}.webp"
    # A manually edited index must never address another document's cached image.
    with item.file.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != meta["hash"]:
            raise Http404
    if not default_storage.exists(name):
        i = number - 1
        col = None
        if part == "panel":
            i, col = divmod(number, 3)
        if part == "cover" and panels:
            i, col = 0, 0
        with item.file.open("rb") as source:
            data = source.read()
        if hashlib.sha256(data).hexdigest() != meta["hash"]:
            raise Http404
        im = render_page(data, meta["format"], i, 3000 if col is not None else 2080)
        if col is not None:
            left, right = COLUMNS[col]
            im = im.crop(
                (
                    round(left * im.width / 842),
                    0,
                    round(right * im.width / 842),
                    im.height,
                )
            )
        w = {"thumb": 300, "cover": 560, "page": 2080, "panel": 1024}[part]
        im.thumbnail((w, 2800), Image.Resampling.LANCZOS)
        im.info.clear()
        buf = BytesIO()
        im.save(buf, format="WEBP", quality=90, method=4)
        actual = default_storage.save(name, ContentFile(buf.getvalue()))
        if actual != name:
            default_storage.delete(actual)
    return name


def warm(item):
    derivative(item, "cover", 1)
    for i in range(1, len(item.reading["pages"]) + 1):
        derivative(item, "page", i)
        derivative(item, "thumb", i)
    for i in range(1, len(item.reading["panels"]) + 1):
        derivative(item, "panel", i)


def allowed(request, permission):
    return (
        request.user.is_active
        and request.user.is_staff
        and request.user.has_perm("hub.view_" + permission)
    )


def educational(preview):
    rows = (
        Edition.objects.exclude(state__in=["rejected", "archived", "withdrawn"])
        if preview
        else Edition.live()
    )
    return rows.filter(kind__in=KINDS)


@require_safe
def image(request, pk, part, number):
    draft = "preview" in request.GET
    if draft and not allowed(request, "edition"):
        raise Http404
    item = get_object_or_404(educational(draft), pk=pk)
    if (
        not item.file
        or item.kind == "fiction"
        or not item.file.storage.exists(item.file.name)
    ):
        raise Http404
    try:
        validate_index(item)
        path = derivative(item, part, number)
        return FileResponse(
            default_storage.open(path, "rb"),
            content_type="image/webp",
            headers={
                "Cache-Control": "private, no-store",
                "X-Robots-Tag": "noindex, nofollow",
            },
        )
    except (OSError, ValidationError, pdf.PdfiumError, IndexError, KeyError) as exc:
        raise Http404 from exc
