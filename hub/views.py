import hashlib

from django import forms
from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.core.cache import cache
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_safe

from .catalog import (
    AUDIENCES,
    CONDITIONS,
    DISCUSSION,
    ENQUIRIES,
    FORMATS,
    LANG,
    PAGES,
    SECTIONS,
    TASKS,
    TOOLS,
)
from .community import community, programme
from .discovery import directory, facilities, norm, pathway, results
from .library import options
from .metadata import describe
from .models import Edition, Event, Facility, Message, Programme, Setting, Update
from .photography import pictures

MAIN = {
    "news": ("News and stories", "समाचार र अनुभव"),
    "events": ("Events", "कार्यक्रम तालिका"),
    "gallery": ("Photo gallery", "तस्बिर सङ्ग्रह"),
    "videos": ("Educational videos", "शैक्षिक भिडियो"),
    "": ("DHEPE Nepal", "डीएचईपीई नेपाल"),
    "conditions": ("Health conditions", "स्वास्थ्य समस्या"),
    "library": ("Health library", "स्वास्थ्य पुस्तकालय"),
    "programmes": ("Programmes", "कार्यक्रम"),
    "facilities": ("Facility directory", "स्वास्थ्य संस्था सूची"),
    "contact": ("Contact us", "सम्पर्क"),
    "search": ("Search", "खोज्नुहोस्"),
    **PAGES,
    **AUDIENCES,
}


def home(request):
    return redirect("/ne/" if request.COOKIES.get("dhepe_lang") == "ne" else "/en/")


def robots(request):
    return HttpResponse(
        "User-agent: *\nDisallow: /admin/\nDisallow: /review-file/\nDisallow: /review/\nDisallow: /files/\nDisallow: /education/\nDisallow: /photos/\nDisallow: /copd-media/\nSitemap: "
        + settings.ORIGIN
        + "/sitemap.xml",
        content_type="text/plain",
    )


def sitemap(request):
    links: list[str] = []
    for lang, _ in LANG:
        paths = [p + "/" if p else "" for p in MAIN if p != "search"]
        for prefix, keys in [
            ("conditions", CONDITIONS),
            ("tools", TOOLS),
            (
                "facilities",
                Facility.listed().filter(language=lang).values_list("pk", flat=True),
            ),
            (
                "news",
                Update.live().filter(language=lang).values_list("slug", flat=True),
            ),
            (
                "events",
                Event.objects.filter(
                    confirmed=True, programme__language=lang
                ).values_list("pk", flat=True),
            ),
            (
                "programmes",
                Programme.objects.filter(language=lang).values_list("slug", flat=True),
            ),
            (
                "library",
                Edition.live()
                .filter(language=lang)
                .exclude(kind="condition")
                .values_list("slug", flat=True),
            ),
        ]:
            paths.extend(f"{prefix}/{key}/" for key in keys)
        links.extend(
            f"<url><loc>{settings.ORIGIN}/{lang}/{p}</loc></url>" for p in paths
        )
    return HttpResponse(
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(links)
        + "</urlset>",
        content_type="application/xml",
    )


def serve(item, attachment=True):
    if not item.file:
        raise Http404
    try:
        response = FileResponse(
            item.file.open(),
            as_attachment=attachment,
            filename=item.slug + "." + item.file.name.split(".")[-1],
        )
    except FileNotFoundError:
        raise Http404
    response["Cache-Control"] = "private, no-store"
    response["Content-Security-Policy"] = "sandbox"
    response["X-Robots-Tag"] = "noindex, nofollow, noarchive"
    return response


@staff_member_required
def preview(request, pk):
    if not request.user.has_perm("hub.view_edition"):
        raise Http404
    return serve(get_object_or_404(Edition, pk=pk))


@require_safe
def download(request, pk):
    item = get_object_or_404(Edition.live(), pk=pk)
    return serve(
        item, not (item.kind in ("audio", "video", "graphic") and "play" in request.GET)
    )


class Contact(forms.ModelForm):
    consent = forms.BooleanField()

    class Meta:
        model = Message
        fields = ["category", "topic", "email", "message", "consent"]

    def __init__(self, lang, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if lang == "ne":
            self.fields["category"].choices = [(k, v[1]) for k, v in ENQUIRIES.items()]
            for f in self.fields.values():
                f.error_messages.update(
                    required="यो विवरण भर्नुहोस्।", invalid="सही विवरण राख्नुहोस्।"
                )


@require_safe
def studio(request, lang, area="", key=""):
    from .book import allowed

    if not (allowed(request, "edition") or allowed(request, "photograph")):
        raise Http404
    return page(request, lang, area, key, studio_mode=True)


def page(request, lang, area="", key="", review_item=None, studio_mode=False):
    from .book import KINDS, allowed, educational
    from .exhibit import gallery, open_reader

    books = (studio_mode or bool(review_item)) and allowed(request, "edition")
    from .local_preview import gallery_files

    local_files = gallery_files(request) if not (studio_mode or review_item) else ()
    photographs = local_files or (
        (studio_mode or bool(review_item)) and allowed(request, "photograph")
    )
    prefix = "/review/site" if studio_mode or review_item else ""
    if lang not in ("en", "ne") or (
        area not in MAIN and not (area == "tools" and key in TOOLS)
    ):
        raise Http404
    i = int(lang == "ne")

    def tr(en, ne):
        return (en, ne)[i]

    def labels(table):
        return {k: v[i] for k, v in table.items()}

    programs = Programme.objects.filter(language=lang).order_by("pk")
    live = Edition.live().filter(language=lang)
    resources = live.exclude(kind="condition")
    q = request.GET.get("q", "").strip()[:100]
    kinds = set(educational(books).order_by().values_list("kind", flat=True).distinct())
    subjects = {
        slug: dict(short=words[i], focus=words[i + 2], question=words[i + 4])
        for slug, words in DISCUSSION.items()
    }
    other = "en" if i else "ne"
    query = request.GET.copy()
    if query.get("language") == lang:
        query.pop("language", None)
    suffix = ("?" + query.urlencode()) if query else ""
    ctx = dict(
        studio=studio_mode,
        local_gallery=bool(local_files),
        book_preview=books,
        photo_preview=photographs,
        preview_prefix=prefix,
        subjects=subjects,
        lite=request.COOKIES.get("dhepe_lite") == "1",
        menu_photo=pictures("menu", lang, preview=photographs),
        recommendation=resources.filter(featured=True).first(),
        photo=pictures(key or area, lang, preview=photographs),
        slides=pictures("hero", lang, None, photographs) if not area else [],
        community=pictures("community", lang, preview=photographs) if not area else [],
        subject=subjects.get(key) if area == "conditions" else None,
        audience_page=area in AUDIENCES,
        parent=MAIN.get(area, ("", ""))[i],
        lang=lang,
        base=prefix + "/" + lang + "/",
        opposite=prefix + "/" + other + "/",
        alt=prefix
        + ("/en/" if i else "/ne/")
        + request.path.removeprefix(prefix)[4:]
        + suffix,
        area=area,
        key=key,
        title=MAIN.get(area, ("", ""))[i],
        conditions=labels(CONDITIONS),
        audiences=labels(AUDIENCES),
        formats=labels(FORMATS),
        collections={k: FORMATS[k][i] for k in KINDS if k in kinds},
        programs=programs,
        tools=labels(TOOLS),
        pages=labels(PAGES),
        q=q,
        disclaimer=PAGES["disclaimer"][i + 2],
        canonical=settings.ORIGIN + request.path,
        setting=Setting.objects.filter(language=lang).first(),
    )
    if area == "library" and key and not review_item and open_reader(ctx, request):
        return public_response(request, ctx)
    if area == "conditions" and key in CONDITIONS:
        pathway(ctx, request, resources, i)
    if (
        review_item
        or (area == "conditions" and key == "copd")
        or (
            area == "library"
            and key
            and resources.exclude(kind__in=KINDS)
            .filter(condition="copd", slug=key)
            .exists()
        )
    ):
        from hub.copd.views import compose

        if books and not review_item and area == "conditions":
            review_item = (
                Edition.objects.filter(slug="copd", language=lang, kind="condition")
                .exclude(state__in=["rejected", "archived", "withdrawn"])
                .order_by("-version")
                .first()
            )
        compose(ctx, request, review_item)
        response = public_response(request, ctx)
        response["Cache-Control"] = "private, no-store"
        if review_item:
            response["X-Robots-Tag"] = "noindex, nofollow"
        return response
    if key:
        if area == "conditions" and key in CONDITIONS:
            ctx.update(
                title=CONDITIONS[key][i],
                item=live.filter(kind="condition", condition=key).first(),
            )
        elif area == "facilities":
            facilities(ctx, request, i)
        elif area in ("news", "events"):
            community(ctx, request)
            if ctx.get("story"):
                ctx["resources"] = resources.filter(slug=ctx["story"].related)
        elif area == "library":
            item = resources.filter(slug=key).first()
            if (
                not item
                and not Edition.live()
                .filter(slug=key)
                .exclude(kind="condition")
                .exists()
            ):
                raise Http404
            ctx.update(
                item=item,
                title=item.title
                if item
                else tr("Translation unavailable", "अनुवाद उपलब्ध छैन"),
                related=resources.filter(condition=item.condition).exclude(pk=item.pk)[
                    :6
                ]
                if item
                else [],
            )
        elif area == "programmes":
            p = programs.filter(slug=key).first()
            if not p:
                if not Programme.objects.filter(language=other, slug=key).exists():
                    raise Http404
                ctx.update(
                    title=tr("Translation unavailable", "अनुवाद उपलब्ध छैन"),
                    untranslated=True,
                )
                return public_response(request, ctx)
            ctx.update(
                program=p,
                title=p.title,
                events=Event.objects.filter(
                    programme=p, confirmed=True, date__gte=timezone.localdate()
                ),
            )
            programme(ctx, p, resources)
        elif area == "tools":
            prompts = [x[i] for x in TOOLS[key][2]]
            topic = request.GET.get("condition", "")
            if key == "visit" and topic in subjects:
                ctx["topic"] = topic
                prompts.insert(0, subjects[topic]["question"])
            if request.GET.get("download") == "text":
                body = "\n\n".join(
                    [
                        "DHEPE Nepal",
                        str(TOOLS[key][i]),
                        *[
                            prompt + "\n____________________________"
                            for prompt in prompts
                        ],
                        PAGES["disclaimer"][i + 2],
                    ]
                )
                return HttpResponse(
                    body,
                    content_type="text/plain; charset=utf-8",
                    headers={
                        "Content-Disposition": f'attachment; filename="DHEPE-{key}-{lang}.txt"'
                    },
                )
            ctx.update(title=TOOLS[key][i], prompts=prompts)
        else:
            raise Http404
        if ctx.get("item"):
            ctx["sections"] = [
                (k, v[i], getattr(ctx["item"], k))
                for k, v in SECTIONS.items()
                if getattr(ctx["item"], k)
            ]
    elif area == "conditions":
        directory(ctx, request, resources, i)
    elif area in PAGES:
        ctx["copy"] = PAGES[area][i + 2]
    elif area == "contact":
        payload = request.POST.copy() if request.method == "POST" else None
        if payload is not None and payload.get("rating") in {"yes", "partly", "no"}:
            payload["category"] = "feedback"
            payload["message"] = payload["rating"] + " " + payload.get("message", "")
        form = Contact(
            lang,
            payload,
            initial={
                "category": request.GET.get("type", "enquiry"),
                "topic": request.GET.get("topic", "")[:150],
            },
        )
        if request.method == "POST" and request.POST.get("website"):
            form.add_error(None, tr("Please try again.", "फेरि प्रयास गर्नुहोस्।"))
        if form.is_valid():
            token = (
                "contact:"
                + hashlib.sha256(
                    str(request.META.get("REMOTE_ADDR")).encode()
                ).hexdigest()
            )
            cache.add(token, 0, 600)
            if cache.incr(token) > 5:
                form.add_error(None, tr("Please try later.", "पछि प्रयास गर्नुहोस्।"))
            else:
                form.save()
                return redirect(request.path + "?sent=1")
        ctx.update(form=form)
    elif area == "facilities":
        facilities(ctx, request, i)
    elif area in ("news", "events", "programmes"):
        community(ctx, request)
    elif area == "gallery":
        gallery(ctx, request)
    elif area in ("library", "videos"):
        options(ctx, request, i)
    elif area == "search":
        hits = results(lang, norm(q))
        if request.GET.get("suggest"):
            return JsonResponse(
                {"hits": [[title, path, group] for _, group, title, path in hits[:8]]},
                headers={"Cache-Control": "private, no-store"},
            )
        groups: dict[str, list[tuple[str, str]]] = {}
        for _, group, title, path in hits:
            groups.setdefault(group, []).append((title, path))
        ctx.update(groups=groups, count=len(hits))
    elif area in AUDIENCES:
        ctx["results"] = resources.filter(Q(audience=area) | Q(audience="")).order_by(
            "-featured", "-published"
        )[:6]
        ctx["worksheets"] = {
            k: v[i]
            for k, v in TOOLS.items()
            if k
            in {
                "patients": ["visit", "discharge", "family"],
                "caregivers": ["care", "family", "visit"],
                "health-workers": ["teach", "family", "discharge"],
                "institutions": ["teach", "discharge"],
            }[area]
        }
    else:
        # Illustrated guides and stories already have dedicated homepage sections.
        other_resources = resources.exclude(kind__in=["illustrated", "fiction"])
        ctx.update(
            tasks=[(icon, path, words[i]) for icon, path, *words in TASKS],
            videos=resources.filter(kind="video")[:3],
            featured=other_resources.filter(featured=True)[:3],
            latest=other_resources.filter(featured=False)[:4],
        )
        community(ctx, request)
        setting = ctx["setting"]
        if setting and setting.lead_condition in subjects:
            ctx["subjects"] = {
                setting.lead_condition: subjects[setting.lead_condition],
                **subjects,
            }
        ctx["programs"] = programs.order_by("-featured", "pk")
    return public_response(request, ctx)


def public_response(request, ctx):
    from .exhibit import populate

    if ctx.get("studio") or ctx.get("local_gallery"):
        ctx["review_mode"] = True
    populate(ctx, request)
    describe(ctx, request)
    response = render(request, "page.html", ctx)
    response["Cache-Control"] = "private, no-store"
    if ctx.get("review_mode"):
        response["X-Robots-Tag"] = "noindex, nofollow, noarchive"
        response["Referrer-Policy"] = (
            "same-origin" if ctx.get("local_gallery") else "no-referrer"
        )
    response["Vary"] = "Cookie"
    if not ctx.get("review_mode") and request.COOKIES.get("dhepe_lang") != ctx["lang"]:
        response.set_cookie(
            "dhepe_lang",
            ctx["lang"],
            max_age=15552000,
            secure=request.is_secure(),
            httponly=True,
            samesite="Lax",
        )
    response["Content-Security-Policy"] = (
        "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
    )
    return response


def error_page(code):
    def render_error(request, exception=None, reason=None):
        return render(
            request,
            "error.html",
            {"lang": "ne" if request.path.startswith("/ne/") else "en", "code": code},
            status=code,
        )

    return render_error


csrf_error = error_page(403)
