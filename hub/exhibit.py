"""Assemble the same server-rendered collections in public and permission-scoped views."""

from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404

from .book import KINDS, educational
from .catalog import CONDITIONS
from .photography import inventory, localise

CATEGORIES = {
    "screening": ("Community screening", "सामुदायिक जाँच"),
    "breathing": ("Respiratory health", "श्वासप्रश्वास"),
    "counselling": ("Counselling", "परामर्श"),
    "education": ("Health education", "स्वास्थ्य शिक्षा"),
    "training": ("Health worker training", "स्वास्थ्यकर्मी तालिम"),
    "outreach": ("Community outreach", "समुदायमा सेवा"),
    "support": ("Facility support", "संस्थालाई सहयोग"),
    "team": ("HCAN team", "एचसीएएन टोली"),
    "rural": ("Rural Nepal", "ग्रामीण नेपाल"),
}
PAPER_LINKS = {
    "understanding": 1,
    "risks": 2,
    "symptoms": 3,
    "spirometry": 3,
    "daily-care": 4,
    "clean-air": 2,
    "inhalers": 5,
    "flare-ups": 10,
    "activity": 9,
    "wellbeing": 4,
    "caregiver": 11,
    "hospital": 11,
    "oxygen": 4,
}


def exists(obj):
    f = obj.source_file if hasattr(obj, "source_file") else obj.file
    return bool(f and f.storage.exists(f.name))


def gallery(ctx, request):
    i = int(ctx["lang"] == "ne")
    ctx["photo"] = []
    group = request.GET.get("category", "")
    photos = inventory(ctx["photo_preview"]).filter(
        Q(placement="gallery") | Q(in_gallery=True)
    )
    available = set(photos.values_list("category", flat=True))
    categories = {
        key: labels[i] for key, labels in CATEGORIES.items() if key in available
    }
    if group in categories:
        photos = photos.filter(category=group)
    results = Paginator(photos.select_related("programme"), 12).get_page(
        request.GET.get("page")
    )
    ctx.update(
        title=("Health education in action", "स्वास्थ्य शिक्षा व्यवहारमा")[i],
        categories=categories,
        category=group,
        album=results,
        photos=[localise(p, ctx["lang"]) for p in results if exists(p)],
    )


def open_reader(ctx, request):
    rows = educational(ctx["book_preview"]).filter(slug=ctx["key"])
    revision = request.GET.get("revision", "")
    if ctx["book_preview"] and revision.isdecimal() and len(revision) < 12:
        rows = rows.filter(pk=revision)
    obj = rows.filter(language=ctx["lang"]).order_by("-version").first()
    if not obj and ctx["lang"] == "en":
        obj = rows.filter(language="ne").order_by("-version").first()
    if not obj:
        return False
    if obj.kind != "fiction" and not exists(obj):
        raise Http404
    ctx.update(
        item=obj,
        title=obj.title,
        study=obj,
        related_keys=[k for k in (obj.condition, obj.second_condition) if k],
    )
    if obj.kind == "fiction":
        return True
    pages = obj.reading["pages"]
    panels = obj.reading["panels"]
    easy = request.GET.get("mode") == "easy" and panels
    total = len(panels) if easy else len(pages)
    raw = request.GET.get("p", "1")
    number = max(1, min(total, int(raw))) if raw.isdecimal() and len(raw) < 4 else 1
    first = max(1, 3 * (number - 1)) if not easy else number
    page = panels[number - 1]["page"] if easy else number
    ctx.update(
        page_number=page,
        part="panel" if easy else "page",
        number=number,
        total=total,
        choices=range(1, total + 1),
        panel=panels[number - 1] if easy else None,
        page_range=range(1, len(pages) + 1),
        first_panel=first,
        printing=request.GET.get("print") == "1",
        landscape=pages[0][0] > pages[0][1],
    )
    return True


def populate(ctx, request):
    area = ctx["area"]
    key = ctx["key"]
    if area not in (
        "",
        "conditions",
        "library",
        "caregivers",
        "patients",
        "health-workers",
        "institutions",
        "about-hcan",
        "programmes",
    ):
        return
    if ctx.get("lite"):
        ctx.update(photo=[], slides=[], community=[])
    if area in ("programmes", "about-hcan") and not ctx.get("lite") and not key:
        ctx["field_photo"] = ctx["photo"]
        ctx["photo"] = []
    if not area:
        for slide in ctx["slides"]:
            slide.action = {
                "conditions": ("Explore health conditions", "स्वास्थ्य समस्या हेर्नुहोस्"),
                "copd": ("Explore COPD education", "सीओपीडीबारे पढ्नुहोस्"),
                "hypertension": ("Explore blood pressure", "रक्तचापबारे पढ्नुहोस्"),
                "caregivers": ("Caregiver resources", "हेरचाह सामग्री"),
                "programmes": ("Explore programmes", "कार्यक्रम हेर्नुहोस्"),
            }.get(slide.destination, ("Read more", "थप पढ्नुहोस्"))[
                int(ctx["lang"] == "ne")
            ]
    if area == "library" and not key:
        kinds = set(educational(ctx.get("book_preview")).values_list("kind", flat=True))
        ctx["collections"] = {k: ctx["formats"][k] for k in KINDS if k in kinds}
        return
    if area == "conditions" and not key:
        return
    if area in ("about-hcan", "programmes"):
        return
    if key and area == "library" and not (ctx.get("study") or ctx.get("copd")):
        return
    target = key if area == "conditions" else getattr(ctx.get("item"), "condition", "")
    rows = educational(ctx.get("book_preview")).order_by("position", "slug", "-version")
    if target:
        rows = rows.filter(Q(condition=target) | Q(second_condition=target))
    elif area:
        rows = rows.filter(Q(audience="") | Q(audience=area))
    if ctx["lang"] == "ne":
        rows = rows.filter(language="ne")
    content: dict = {}
    for obj in rows:
        if obj.kind != "fiction" and not exists(obj):
            continue
        if obj.slug not in content or (
            obj.language == ctx["lang"] and content[obj.slug].language != ctx["lang"]
        ):
            content[obj.slug] = obj
    current = ctx.get("study")
    if current:
        content.pop(current.slug, None)
    groups = {kind: [e for e in content.values() if e.kind == kind] for kind in KINDS}
    guides = groups["illustrated"]
    if not target and area:
        guides = guides[:3]
    if area == "library" and key and ctx.get("copd"):
        panel = PAPER_LINKS.get(key.removeprefix("copd-"))
        if panel and guides and len(guides[0].reading["panels"]) >= panel:
            ctx["lesson_title"] = guides[0].reading["panels"][panel - 1]["title"]
        else:
            panel = None
        ctx.update(
            lesson_panel=panel, lesson_guide=guides[0] if guides and panel else None
        )
        if not ctx["lite"] and ctx.get("photo"):
            ctx["lesson_photo"] = ctx["photo"][0]
        return
    entry = 3 if target == "alcohol-related-liver-disease" else 1
    ctx.update(
        guides=guides,
        guide_start=entry,
        stories=groups["fiction"]
        if area in ("", "conditions", "library", "patients", "caregivers")
        else [],
        awareness=groups["outreach"][:3]
        if target == "copd" or area == "health-workers"
        else [],
        topic_name=CONDITIONS.get(target, ("", ""))[int(ctx["lang"] == "ne")],
    )
