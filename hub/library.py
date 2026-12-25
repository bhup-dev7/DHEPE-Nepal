from datetime import date

from django.core.paginator import Paginator
from django.db.models import Case, Q, Value, When

from .catalog import LANG, SECTIONS
from .discovery import topics
from .models import Edition


def keywords(q):
    return (
        Q(title__icontains=q)
        | Q(summary__icontains=q)
        | Q(overview__icontains=q)
        | Q(condition__in=topics(q))
    )


def options(ctx, request, i):
    params = request.GET
    lang = params.get("language", ctx["lang"])
    if lang not in ("ne", "en", "all"):
        lang = ctx["lang"]
    data = Edition.live().exclude(kind="condition")
    if ctx["area"] == "videos":
        data = data.filter(kind="video")
    if lang != "all":
        data = data.filter(language=lang)
    fields = [
        ("condition", ("Condition", "स्वास्थ्य समस्या"), ctx["conditions"]),
        ("audience", ("Audience", "कसका लागि"), ctx["audiences"]),
        ("kind", ("Format", "ढाँचा"), ctx["formats"]),
        ("topic", ("Topic", "विषय"), {k: v[i] for k, v in SECTIONS.items()}),
        ("language", ("Language", "भाषा"), dict(LANG)),
        (
            "length",
            ("Duration", "अवधि"),
            {
                "short": ("Under 5 minutes", "५ मिनेटभन्दा कम")[i],
                "long": ("5 minutes or more", "५ मिनेट वा बढी")[i],
            },
        ),
        (
            "sort",
            ("Sort by", "क्रम"),
            {
                "new": ("Newest", "नयाँ पहिले")[i],
                "old": ("Oldest", "पुरानो पहिले")[i],
                "az": ("Title", "शीर्षक")[i],
            },
        ),
    ]
    filters = []
    chips = []

    def chip(field, label):
        query = params.copy()
        query.pop(field, None)
        query.pop("page", None)
        chips.append((label, query.urlencode()))

    for key, labels, values in fields:
        if ctx["area"] == "videos" and key == "kind":
            continue
        value = lang if key == "language" else params.get(key, "")
        filters.append((key, labels[i], values, value))
        if value not in values:
            continue
        if key in params:
            chip(key, values[value])
        if key in ("condition", "kind", "audience"):
            if key == "kind" and value == "leaflet":
                data = data.filter(Q(layout="leaflet") | Q(kind="leaflet"))
            elif key == "audience":
                data = data.filter(Q(audience=value) | Q(audience=""))
            else:
                data = data.filter(**{key: value})
        if key == "topic":
            data = data.exclude(**{value: ""})
        if key == "length":
            short = Q(duration__regex=r"^0?[0-4]:[0-5][0-9]$")
            data = data.filter(duration__regex=r"^\d+:[0-5][0-9]$").filter(
                short if value == "short" else ~short
            )
    if params.get("downloadable"):
        chip("downloadable", ("Downloads", "डाउनलोड")[i])
        data = data.exclude(file="")
    for key, op in (("since", "gte"), ("until", "lte")):
        if params.get(key):
            chip(key, params[key])
            try:
                data = data.filter(
                    **{"published__" + op: date.fromisoformat(params[key])}
                )
            except ValueError:
                data = data.none()
    q = ctx["q"]
    if q:
        chip("q", q)
        data = data.filter(keywords(q))
    orders = {
        "old": ("published", "pk"),
        "az": ("title", "pk"),
        "new": ("-published", "-pk"),
    }
    data = data.order_by(
        *orders.get(
            params.get("sort"),
            (
                Case(When(title__istartswith=q, then=Value(0)), default=Value(1)),
                "-featured",
                "-published",
                "pk",
            ),
        )
    )
    ctx.update(
        filters=filters,
        chips=chips,
        results=Paginator(data, 9).get_page(params.get("page")),
    )
