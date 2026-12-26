import unicodedata

from .catalog import CONDITIONS, DISCUSSION

CATEGORIES = {
    "respiratory": ("Respiratory health", "श्वासप्रश्वास", ["copd", "pneumonia"]),
    "cardiac": ("Cardiovascular health", "मुटु र रक्तनली", ["hypertension"]),
    "metabolic": (
        "Diabetes and metabolic health",
        "मधुमेह र चयापचय",
        ["type-2-diabetes"],
    ),
    "kidney": ("Kidney health", "मिर्गौला", ["chronic-kidney-disease"]),
    "liver": ("Liver health", "कलेजो", ["alcohol-related-liver-disease"]),
    "alcohol": (
        "Alcohol-related health",
        "मदिरासँग सम्बन्धित स्वास्थ्य",
        ["alcohol-dependence", "alcohol-related-liver-disease"],
    ),
}
ALIASES = {
    "copd": [
        "सीओपीडी",
        "सिओपिडी",
        "सी ओ पी डी",
        "chronic obstructive pulmonary disease",
        "copd",
        "phokso",
    ],
    "hypertension": [
        "bp",
        "high blood pressure",
        "उच्च रक्तचाप",
        "raktachap",
        "hypertention",
        "htn",
    ],
    "type-2-diabetes": [
        "sugar",
        "चिनी रोग",
        "madhumeha",
        "madhumeh",
        "diabetis",
        "t2dm",
        "diabetes",
        "मधुमेह",
    ],
    "chronic-kidney-disease": ["ckd", "दीर्घकालीन मिर्गौला रोग", "मृगौला", "mirgaula"],
    "pneumonia": ["निमोनिया", "nimoniya", "pnumonia"],
}


def norm(s):
    return " ".join(
        unicodedata.normalize("NFC", s.casefold()).replace("-", " ").split()
    )


def rank(q, labels, aliases=()):
    q = norm(q)
    if not q:
        return 1
    words = [norm(s) for s in (*labels, *aliases)]
    if q in words:
        return 4
    if any(s.startswith(q) for s in words):
        return 3
    if any(q in s for s in words):
        return 2
    if all(len(t) > 1 and any(t in s for s in words) for t in q.split()):
        return 1
    return 0


def topics(q):
    scores = {
        k: rank(q, (*v, *DISCUSSION[k][:2]), ALIASES.get(k, ()))
        for k, v in CONDITIONS.items()
    }
    return [
        k for k in sorted(scores, key=scores.__getitem__, reverse=True) if scores[k]
    ]


def directory(ctx, request, resources, i):
    group = request.GET.get("group", "")
    keys = topics(ctx["q"])
    if group:
        keys = [k for k in keys if k in CATEGORIES.get(group, (None, None, []))[2]]
    if request.GET.get("order") == "az":
        keys.sort(key=lambda k: ctx["subjects"][k]["short"])
    from django.db.models import Q

    from .book import KINDS, educational

    books = educational(ctx["book_preview"])
    if ctx["lang"] == "ne":
        books = books.filter(language="ne")
    relevant = (resources.exclude(kind__in=KINDS) | books).filter(
        Q(condition__in=keys) | Q(second_condition__in=keys)
    )
    kinds = (
        relevant.order_by()
        .values_list("condition", "second_condition", "kind")
        .distinct()
    )
    for primary, secondary, kind in kinds:
        for k in (primary, secondary):
            if k in keys:
                media = ctx["subjects"][k].setdefault("media", [])
                if ctx["formats"][kind] not in media:
                    media.append(ctx["formats"][kind])
    ctx.update(
        directory={k: ctx["subjects"][k] for k in keys},
        categories={k: v[i] for k, v in CATEGORIES.items()},
        related=relevant.order_by("-featured", "-published", "pk")[:4],
    )


JOURNEYS = {
    "new": ("I am newly diagnosed", "भर्खरै रोग पत्ता लागेको छ", "visit", "patients"),
    "learn": ("Understand my condition", "रोगबारे बुझ्न चाहन्छु", "family", "patients"),
    "daily": ("Everyday care", "दैनिक हेरचाह", "care", "patients"),
    "family": ("Caring for someone", "परिवारको हेरचाह", "family", "caregivers"),
    "staff": ("I am a health worker", "म स्वास्थ्यकर्मी हुँ", "teach", "health-workers"),
}


def pathway(ctx, request, resources, i):
    from django.db.models import Case, Q, Value, When

    key = ctx["key"]
    choice = request.GET.get("journey", "new")
    if choice not in JOURNEYS:
        choice = "new"
    _, _, tool, audience = JOURNEYS[choice]
    related = resources.filter(Q(condition=key) | Q(second_condition=key))
    ordered = related.order_by(
        Case(
            When(audience=audience, then=Value(0)),
            When(audience="", then=Value(1)),
            default=Value(2),
        ),
        "-featured",
        "position",
    )
    ctx.update(
        journey=choice,
        paths={k: v[i] for k, v in JOURNEYS.items()},
        activity=tool,
        action_label=ctx["tools"][tool],
        related=ordered,
        first_lesson=ordered.first(),
        neighbours={k: v["short"] for k, v in ctx["subjects"].items() if k != key},
    )


def results(lang, q):
    from django.db.models import Q

    from .catalog import TOOLS
    from .library import keywords
    from .models import Edition, Facility, Programme
    from .views import MAIN

    i = int(lang == "ne")
    hits = []

    def add(section, label, path, score):
        if score:
            hits.append((score, section[i], str(label), f"/{lang}/{path}/"))

    if not q:
        return []
    for k in topics(q):
        add(
            ("Health conditions", "स्वास्थ्य समस्या"),
            CONDITIONS[k][i],
            "conditions/" + k,
            5,
        )
    for k, v in TOOLS.items():
        add(("Worksheets", "अभ्यास फाराम"), v[i], "tools/" + k, rank(q, v[:2]))
    for k, page in MAIN.items():
        if k and k != "search":
            add(
                ("General information", "सामान्य जानकारी"), page[i], k, rank(q, page[:2])
            )
    for p in Programme.objects.filter(language=lang):
        add(
            ("Programmes", "कार्यक्रम"),
            p.title,
            "programmes/" + p.slug,
            rank(q, [p.title, p.objective]),
        )
    for f in (
        Facility.listed()
        .filter(language=lang)
        .filter(
            Q(name__icontains=q) | Q(services__icontains=q) | Q(district__icontains=q)
        )[:30]
    ):
        add(("Facilities", "स्वास्थ्य संस्था"), f.name, "facilities/" + str(f.pk), 2)
    for obj in (
        Edition.live()
        .filter(
            Q(language=lang)
            | Q(language="ne", kind__in=["illustrated", "fiction", "outreach"])
        )
        .exclude(kind="condition")
        .filter(keywords(q))[:80]
    ):
        group = {"article": ("Articles", "लेख"), "video": ("Videos", "भिडियो")}.get(
            obj.kind, ("Education", "शिक्षा सामग्री")
        )
        add(group, obj.title, "library/" + obj.slug, rank(q, [obj.title]) or 1)
    return sorted(hits, key=lambda v: -v[0])


def facilities(ctx, request, i):
    from django.core.paginator import Paginator
    from django.db.models import Q
    from django.http import Http404
    from django.shortcuts import get_object_or_404

    from .models import Facility

    data = Facility.listed().filter(language=ctx["lang"])
    key = ctx["key"]
    if key:
        if not key.isdecimal() or len(key) > 12:
            raise Http404
        item = get_object_or_404(data, pk=key)
        ctx.update(facility=item, title=item.name, alt=ctx["opposite"] + "facilities/")
        return
    fields = []
    ctx["geography"] = list(
        data.order_by()
        .values("province", "district", "municipality", "ward")
        .distinct()
    )
    for k, label in [
        ("province", ("Province", "प्रदेश")),
        ("district", ("District", "जिल्ला")),
        ("municipality", ("Municipality", "पालिका")),
        ("ward", ("Ward", "वडा")),
        ("facility_type", ("Type", "प्रकार")),
    ]:
        opts = sorted({v for v in data.values_list(k, flat=True) if v})
        value = request.GET.get(k, "")
        fields.append((k, label[i], opts, value))
        if value:
            data = data.filter(**{k: value})
    q = ctx["q"]
    data = data.filter(
        Q(name__icontains=q)
        | Q(address__icontains=q)
        | Q(district__icontains=q)
        | Q(province__icontains=q)
        | Q(services__icontains=q)
        | Q(facility_type__icontains=q)
        | Q(municipality__icontains=q)
    )
    if request.GET.get("service"):
        data = data.filter(services__icontains=request.GET["service"][:100])
    ctx.update(
        fields=fields,
        results=Paginator(data.order_by("name", "pk"), 12).get_page(
            request.GET.get("page")
        ),
    )
