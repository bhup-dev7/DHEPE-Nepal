from datetime import timedelta
from datetime import timezone as tz

from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import Event, Photograph, Programme, Update
from .photography import localise


def calendar(request, lang, pk):
    event = get_object_or_404(Event, pk=pk, confirmed=True, programme__language=lang)
    if event.past:
        raise Http404

    def escape(s):
        return (
            s.replace("\\", "\\\\")
            .replace("\r", "")
            .replace("\n", "\\n")
            .replace(",", "\\,")
            .replace(";", "\\;")
        )

    def utc(dt):
        return dt.astimezone(tz.utc).strftime("%Y%m%dT%H%M%SZ")

    start = (
        "DTSTART:" + utc(event.starts_at)
        if event.start_time
        else "DTSTART;VALUE=DATE:" + event.date.strftime("%Y%m%d")
    )
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//HCAN//DHEPE Nepal//EN",
        "BEGIN:VEVENT",
        f"UID:event-{pk}@{request.get_host()}",
        "DTSTAMP:" + utc(timezone.now()),
        start,
    ]
    if not event.start_time:
        lines.append(
            "DTEND;VALUE=DATE:"
            + ((event.end_date or event.date) + timedelta(days=1)).strftime("%Y%m%d")
        )
    lines += [
        "SUMMARY:" + escape(event.title),
        "LOCATION:" + escape(event.place),
        "END:VEVENT",
        "END:VCALENDAR",
        "",
    ]
    return HttpResponse(
        "\r\n".join(lines),
        content_type="text/calendar; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=event.ics"},
    )


def community(ctx, request):
    lang, area, key = ctx["lang"], ctx["area"], ctx["key"]
    today = timezone.localdate()
    events = (
        Event.objects.filter(confirmed=True, programme__language=lang)
        .select_related("programme")
        .order_by("date")
    )
    upcoming = events.filter(Q(date__gte=today) | Q(end_date__gte=today))
    updates = Update.live().filter(language=lang).select_related("picture", "programme")
    if area == "news" and key:
        record = get_object_or_404(updates, slug=key)
        ctx.update(
            story=record,
            title=record.title,
            meta=record.summary,
            photo=[localise(record.picture, lang)] if record.picture else [],
        )
        if not Update.live().filter(slug=key).exclude(language=lang).exists():
            ctx["alt"] = ctx["opposite"] + "news/"
    elif area == "events" and key:
        if not key.isdecimal() or len(key) > 12:
            raise Http404
        event = get_object_or_404(events, pk=key)
        ctx.update(event=event, title=event.title, alt=ctx["opposite"] + "events/")
    elif area == "events":
        ctx.update(
            events=upcoming, past=events.exclude(pk__in=upcoming).order_by("-date")
        )
    elif area == "news":
        if request.GET.get("category"):
            updates = updates.filter(category=request.GET["category"])
        ctx.update(
            results=Paginator(
                updates.filter(
                    Q(title__icontains=ctx["q"]) | Q(summary__icontains=ctx["q"])
                ),
                9,
            ).get_page(request.GET.get("page"))
        )
    elif area == "programmes":
        i = int(lang == "ne")
        labels = ["प्रस्तावित", "योजनामा", "परीक्षणमा", "सञ्चालनमा", "सम्पन्न"]
        ctx["statuses"] = {
            v: (label, labels[n])[i]
            for n, (v, label) in enumerate(Programme._meta.get_field("status").choices)
        }
        programmes = ctx["programs"].order_by("-featured", "pk")
        if request.GET.get("status"):
            programmes = programmes.filter(status=request.GET["status"])
        ctx.update(filtered=programmes)
    else:
        ctx.update(updates=updates[:3], events=upcoming[:3])


def programme(ctx, p, resources):
    ctx["photos"] = [
        localise(pic, p.language)
        for pic in Photograph.available().filter(programme=p, placement="gallery")[:12]
    ]
    ctx["updates"] = Update.live().filter(programme=p, language=p.language)
    ctx["resources"] = resources.filter(slug__in=ctx["updates"].values("related"))
