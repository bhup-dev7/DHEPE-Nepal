import tempfile
from datetime import timedelta
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from PIL import Image

from .models import Photograph


class RedesignTests(TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        ctx = override_settings(MEDIA_ROOT=temp.name)
        ctx.enable()
        self.addCleanup(ctx.disable)

    def image(self):
        b = BytesIO()
        Image.new("RGB", (900, 700), "teal").save(b, "JPEG", comment=b"secret")
        return SimpleUploadedFile("test.jpg", b.getvalue(), content_type="image/jpeg")

    def test_import_guides_new_install_without_creating_accounts(self):
        from django.contrib.auth.models import User
        from django.core.management import call_command
        from django.core.management.base import CommandError

        from .models import Edition

        with self.assertRaisesRegex(CommandError, "EDITOR_USERNAME is a placeholder"):
            call_command("import_copd", editor="EDITOR_USERNAME")
        self.assertFalse(User.objects.exists())
        self.assertFalse(Edition.objects.exists())

    def test_photo(self):
        p = Photograph(
            source_file=self.image(),
            title="Test",
            title_ne="परीक्षण",
            alt="An image",
            alt_ne="चित्र",
            credit="Test",
            source="Test",
            placement="hero",
        )
        p.full_clean()
        p.save()
        url = f"/photos/{p.pk}/"
        self.assertEqual(self.client.get(url + "480.webp").status_code, 404)
        self.assertEqual(self.client.get(url + "480.webp?preview=1").status_code, 404)
        with self.assertRaises(ValidationError):
            Photograph(source_file=self.image()).save()
        p.permission = p.approved = True
        p.consent = "verified"
        p.evidence = "private test"
        p.save()
        page = self.client.get("/ne/")
        self.assertContains(page, 'alt="चित्र"')
        self.assertNotContains(page, p.source_file.name)
        for suffix, dims in [("480.webp", (480, 408)), ("800.jpeg", (800, 560))]:
            res = self.client.get(url + suffix)
            self.assertEqual(Image.open(BytesIO(res.content)).size, dims)
            self.assertNotIn(b"secret", res.content)
        p.permission = False
        p.save()
        self.assertEqual(self.client.get(url + "480.webp").status_code, 404)
        p.permission = p.approved = True
        p.starts = timezone.now() - timedelta(days=2)
        p.expires = timezone.now() - timedelta(days=1)
        p.save()
        self.assertEqual(self.client.get(url + "480.webp").status_code, 404)

    def test_library(self):
        from django.contrib.auth.models import User

        from .models import Edition

        editor = User.objects.create_user("review-test")
        for n in range(13):
            Edition.objects.create(
                slug=f"lesson-{n}",
                title=f"Education {n:02}",
                editor=editor,
                condition="hypertension",
                kind="article",
                language="en",
                published=timezone.localdate(),
                review_due=timezone.localdate() + timedelta(days=10),
                state="published" if n < 12 else "draft",
            )
        res = self.client.get("/en/library/?q=BP&kind=article&sort=az&page=2")
        self.assertContains(res, "Education 09")
        self.assertNotContains(res, "Education 12")
        self.assertEqual(res.context["results"].paginator.count, 12)
        self.assertNotContains(
            self.client.get("/en/library/?downloadable=1"), "Education 10"
        )
        self.assertNotContains(self.client.get("/ne/library/"), "Education 10")
        self.assertContains(
            self.client.get("/ne/library/?language=en&sort=az"), "Education 02"
        )
        self.assertNotContains(
            self.client.get("/en/library/?topic=medicines"), "Education 02"
        )

    def test_search(self):
        for q, key in [
            ("sugar", "type-2-diabetes"),
            ("चिनी रोग", "type-2-diabetes"),
            ("सीओपीडी", "copd"),
            ("BP", "hypertension"),
            ("high blood pressure", "hypertension"),
            ("diabetis", "type-2-diabetes"),
            ("मधुमेह diabetes", "type-2-diabetes"),
            ("mirgaula", "chronic-kidney-disease"),
        ]:
            self.assertEqual(
                self.client.get("/ne/search/", {"q": q, "suggest": 1}).json()["hits"][
                    0
                ][1],
                f"/ne/conditions/{key}/",
            )
        for q in ["", "cough", "Z" * 500]:
            self.assertFalse(
                self.client.get("/en/search/", {"q": q, "suggest": 1}).json()["hits"]
            )

    def test_editorial_schedule_and_calendar(self):
        from .models import Event, Programme, Update

        programme = Programme.objects.filter(language="en").first()
        s = Update.objects.create(
            slug="sample",
            language="en",
            title="Scheduled programme title",
            summary="Intro",
            category="story",
            body="Test body",
            status="released",
            starts=timezone.now() + timedelta(days=2),
        )
        self.assertNotContains(self.client.get("/en/"), s.title)
        s.starts = timezone.now() - timedelta(days=1)
        with self.assertRaises(ValidationError):
            s.full_clean()
        s.consent_record = "Private evidence"
        s.save()
        self.assertContains(self.client.get("/en/"), s.title)
        self.assertNotContains(self.client.get("/ne/"), s.title)
        self.assertNotContains(self.client.get("/en/news/sample/"), s.consent_record)
        s.expires = timezone.now() - timedelta(hours=1)
        s.save()
        self.assertEqual(self.client.get("/en/news/sample/").status_code, 404)
        e = Event.objects.create(
            title="Test agenda",
            programme=programme,
            date=timezone.localdate(),
            place="Test",
        )
        url = f"/en/calendar/{e.pk}/"
        self.assertEqual(self.client.get(url).status_code, 404)
        e.confirmed = True
        e.save()
        self.assertContains(self.client.get(url), "BEGIN:VEVENT")
        self.assertContains(self.client.get(f"/en/events/{e.pk}/"), "Test")
        e.date -= timedelta(days=1)
        e.save()
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertNotContains(self.client.get("/en/"), e.title)

    def test_facility(self):
        from .models import Facility

        f = Facility.objects.create(
            name="Example clinic",
            province="Example",
            district="North",
            municipality="East",
            services="Testing",
            verified=True,
            evidence="Internal",
            language="ne",
        )
        self.assertContains(
            self.client.get("/ne/facilities/?province=Example&service=Testing"), f.name
        )
        url = f"/ne/facilities/{f.pk}/"
        self.assertEqual(self.client.get(url).status_code, 200)
        f.expires = timezone.localdate()
        f.save()
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertNotContains(self.client.get("/ne/search/?q=Example"), f.name)

    def test_feedback(self):
        from .models import Message

        self.assertEqual(
            self.client.post(
                "/ne/contact/", {"rating": "partly", "consent": "on", "topic": "lesson"}
            ).status_code,
            302,
        )
        self.assertEqual(Message.objects.get().category, "feedback")
        self.assertContains(
            self.client.post("/ne/contact/", {"category": "enquiry"}), 'role="alert"'
        )

    def test_schema(self):
        import json
        import re

        from .models import Setting

        Setting.objects.create(
            language="en", lead_condition="pneumonia", hide_community=True
        )
        page = self.client.get("/en/")
        self.assertNotContains(page, "communities-720.webp")
        self.assertContains(page, 'hreflang="ne"')
        page = self.client.get("/ne/conditions/pneumonia/")
        structured = re.search(
            r'<script type="application/ld\+json">(.*?)</script>',
            page.content.decode(),
        )
        if structured is None:
            raise AssertionError("Missing bilingual page metadata")
        data = json.loads(structured.group(1))
        self.assertEqual(data["@graph"][-1]["inLanguage"], "ne")
        self.assertNotIn("MedicalWebPage", str(data))
