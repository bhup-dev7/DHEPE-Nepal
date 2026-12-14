import hashlib
from datetime import date

from django import forms
from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.core.cache import cache
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_safe

from .catalog import (
    AUDIENCES,
    CONDITIONS,
    DISCUSSION,
    FORMATS,
    LANG,
    PAGES,
    SECTIONS,
    TOOLS,
)
from .models import Edition, Event, Facility, Message, Programme, Setting

MAIN = {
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
        "User-agent: *\nDisallow: /admin/\nDisallow: /review-file/\nDisallow: /review/\nDisallow: /copd-media/\nSitemap: "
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
            self.fields["category"].choices = [
                ("enquiry", "सोधपुछ"),
                ("feedback", "सुझाव"),
            ]
            for f in self.fields.values():
                f.error_messages.update(
                    required="यो विवरण भर्नुहोस्।", invalid="सही विवरण राख्नुहोस्।"
                )


def page(request, lang, area="", key="", review_item=None):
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
    subjects = {
        slug: dict(short=words[i], focus=words[i + 2], question=words[i + 4])
        for slug, words in DISCUSSION.items()
    }
    other = "en" if i else "ne"
    query = request.GET.copy()
    query.pop("language", None)
    suffix = ("?" + query.urlencode()) if query else ""
    ctx = dict(
        subjects=subjects,
        subject=subjects.get(key) if area == "conditions" else None,
        audience_page=area in AUDIENCES,
        parent=MAIN.get(area, ("", ""))[i],
        lang=lang,
        base="/" + lang + "/",
        opposite="/" + other + "/",
        alt=("/en/" if i else "/ne/") + request.path[4:] + suffix,
        area=area,
        key=key,
        title=MAIN.get(area, ("", ""))[i],
        conditions=labels(CONDITIONS),
        audiences=labels(AUDIENCES),
        formats=labels(FORMATS),
        programs=programs,
        tools=labels(TOOLS),
        pages=labels(PAGES),
        q=q,
        disclaimer=PAGES["disclaimer"][i + 2],
        canonical=settings.ORIGIN + request.path,
        setting=Setting.objects.filter(language=lang).first(),
    )
    if (
        review_item
        or (area == "conditions" and key == "copd")
        or (
            area == "library"
            and key
            and resources.filter(condition="copd", slug=key).exists()
        )
    ):
        from hub.copd.views import compose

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
                related=resources.filter(condition=key),
            )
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
    elif area in PAGES:
        ctx["copy"] = PAGES[area][i + 2]
    elif area == "contact":
        form = Contact(
            lang,
            request.POST if request.method == "POST" else None,
            initial={
                "category": request.GET.get("type", "enquiry"),
                "topic": request.GET.get("topic", "")[:150],
            },
        )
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
        facilities = Facility.objects.filter(verified=True, language=lang)
        ctx["districts"] = (
            facilities.order_by("district")
            .values_list("district", flat=True)
            .distinct()
        )
        if request.GET.get("district"):
            facilities = facilities.filter(district=request.GET["district"])
        ctx["facilities"] = facilities.filter(
            Q(name__icontains=q)
            | Q(services__icontains=q)
            | Q(province__icontains=q)
            | Q(facility_type__icontains=q)
            | Q(district__icontains=q)
        )
    elif area in ("library", "search"):
        if area == "search":
            entries = (
                [("conditions/" + k, v) for k, v in CONDITIONS.items()]
                + [("tools/" + k, v) for k, v in TOOLS.items()]
                + list(MAIN.items())[1:]
            )
            ctx["matches"] = [
                (k, v[i])
                for k, v in entries
                if q.casefold() in f"{v[0]} {v[1]}".casefold()
            ]
            ctx["found"] = programs.filter(
                Q(title__icontains=q) | Q(objective__icontains=q)
            )
        selected = request.GET.get("language", lang)
        if selected in ("en", "ne"):
            resources = (
                Edition.live().filter(language=selected).exclude(kind="condition")
            )
        for field in ("condition", "audience", "kind"):
            if request.GET.get(field):
                resources = resources.filter(**{field: request.GET[field]})
        if request.GET.get("since"):
            try:
                resources = resources.filter(
                    published__gte=date.fromisoformat(request.GET["since"])
                )
            except ValueError:
                resources = resources.none()
        ctx["results"] = resources.filter(
            Q(title__icontains=q) | Q(summary__icontains=q) | Q(overview__icontains=q)
        )
        ctx["selected"] = selected
    elif area in AUDIENCES:
        ctx["results"] = resources.filter(Q(audience=area) | Q(audience=""))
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
        ctx.update(
            featured=resources.filter(featured=True)[:3],
            latest=resources.filter(featured=False)[:4],
        )
    return public_response(request, ctx)


def public_response(request, ctx):
    response = render(request, "page.html", ctx)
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
