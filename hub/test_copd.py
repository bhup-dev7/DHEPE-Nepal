import tempfile
from contextlib import closing
from datetime import timedelta
from io import BytesIO, StringIO

from django.contrib.auth.models import Group, User
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client, TestCase, override_settings
from django.utils import timezone
from PIL import Image

from .admin import transition
from .models import Edition, LearningBlock, Review, Setting, validate_captions


class TeachingTests(TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        storage = override_settings(MEDIA_ROOT=directory.name)
        storage.enable()
        cls.addClassCleanup(storage.disable)
        super().setUpClass()

    @classmethod
    def setUpTestData(cls):
        call_command("setup_roles")

        def staff(role):
            u = User.objects.create_user(role, is_staff=True, first_name="Test")
            u.groups.add(Group.objects.get(name=role))
            return u

        cls.author = staff("Content Editor")
        cls.translator = staff("Translation Editor")
        cls.reviewer = staff("Clinical Reviewer")
        cls.manager = staff("Programme Administrator")
        cls.other = staff("Feedback Manager")
        call_command("import_copd", editor=cls.author.username, stdout=StringIO())

    def edition(self, slug, lang="en"):
        return Edition.objects.get(slug=slug, language=lang)

    def release(self, item):
        for actor, action in [
            (self.author, "submit"),
            (self.reviewer, "assess"),
            (self.reviewer, "approve"),
            (self.manager, "publish"),
        ]:
            transition(actor, item.pk, action)

    def test_drafts_private_and_import_preserves_local_work(self):
        self.assertEqual(Edition.objects.count(), 34)
        self.assertEqual(Edition.live().count(), 0)
        with self.assertRaises(CommandError):
            call_command("import_copd", editor=self.translator.username)
        item = self.edition("copd")
        item.title = "Private edition"
        item.save()
        call_command("import_copd", editor=self.author.username, stdout=StringIO())
        self.assertEqual(Edition.objects.count(), 34)
        self.assertEqual(self.edition("copd").title, item.title)
        for path in (
            "/en/conditions/copd/",
            "/en/library/",
            "/en/search/?q=Private",
            "/sitemap.xml",
        ):
            self.assertNotContains(self.client.get(path), item.title)
        preview = f"/review/copd/en/{item.pk}/"
        self.assertEqual(self.client.get(preview).status_code, 302)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(preview).status_code, 404)
        self.client.force_login(self.reviewer)
        page = self.client.get(preview)
        self.assertContains(page, "Staff preview")
        self.assertContains(page, item.title)
        self.assertIn("no-store", page["Cache-Control"])
        self.assertIn("noindex", page["X-Robots-Tag"])
        self.assertEqual(
            self.client.get(f"/review/copd/ne/{item.pk}/").status_code, 404
        )
        self.assertEqual(
            self.client.get("/en/library/copd-understanding/").status_code, 404
        )

    def test_all_previews_and_published_papers(self):
        self.client.force_login(self.author)
        anon = Client()
        for item in Edition.objects.all():
            preview = self.client.get(f"/review/copd/{item.language}/{item.pk}/")
            self.assertContains(preview, item.title)
            if item.layout == "leaflet":
                continue
            self.release(item)
            suffix = (
                "conditions/copd/"
                if item.kind == "condition"
                else "library/" + item.slug + "/"
            )
            self.assertContains(anon.get(f"/{item.language}/{suffix}"), item.title)
        for lang in ("en", "ne"):
            page = anon.get(f"/{lang}/conditions/copd/")
            self.assertEqual(len(page.context["papers"]), 13)
            self.assertEqual(len(page.context["series"][0][1]), 2)
            self.assertContains(page, 'id="warning"')
            self.assertContains(page, "/static/hcan.webp")
            self.assertNotContains(page, "copd-leaflet")
            self.assertContains(page, "/conditions/pneumonia/")

    def test_real_admin_new_edit_order_approve_and_withdraw(self):
        self.client.force_login(self.author)
        path = "/admin/hub/edition/"
        data = dict(
            slug="test-learning",
            kind="handout",
            condition="copd",
            layout="paper",
            language="en",
            title="Workshop",
            summary="Short summary",
            overview="Test lesson",
            sources="Teaching reference",
            position="44",
            review_due=(timezone.localdate() + timedelta(days=45)).isoformat(),
        )
        data.update(
            {
                "blocks-TOTAL_FORMS": 2,
                "blocks-INITIAL_FORMS": 0,
                "blocks-0-kind": "faq",
                "blocks-0-heading": "First",
                "blocks-0-body": "Answer",
                "blocks-0-position": "30",
                "blocks-1-kind": "faq",
                "blocks-1-heading": "Second",
                "blocks-1-body": "Answer",
                "blocks-1-position": "40",
            }
        )
        buffer = BytesIO()
        Image.new("RGB", (15, 15), "white").save(buffer, "PNG")
        data["picture"] = SimpleUploadedFile(
            "preview.png", buffer.getvalue(), content_type="image/png"
        )
        data.update(
            alt_text="Example drawing", caption="Original caption", rights="Test source"
        )
        result = self.client.post(path + "add/", data)
        self.assertEqual(result.status_code, 302)
        obj = self.edition(data["slug"])
        change = path + str(obj.pk) + "/change/"
        data.pop("picture")
        data.update(
            title="New title", alt_text="Revised description", caption="Revised caption"
        )
        data.update(
            {
                "blocks-INITIAL_FORMS": 2,
                "blocks-0-position": 50,
                "blocks-1-position": 10,
            }
        )
        for n, block in enumerate(obj.blocks.all()):
            data[f"blocks-{n}-id"] = block.pk
        self.assertEqual(self.client.post(change, data).status_code, 302)
        self.assertEqual(obj.blocks.first().heading, "Second")
        self.assertEqual(
            Client().get(f"/copd-media/{obj.pk}/picture/").status_code, 404
        )
        with closing(
            self.client.get(f"/copd-media/{obj.pk}/picture/?preview=1")
        ) as preview:
            self.assertEqual(preview.status_code, 200)
            self.assertTrue(b"".join(preview.streaming_content))
        self.assertNotContains(Client().get("/en/conditions/copd/"), "New title")
        for actor, action in [
            (self.author, "submit"),
            (self.reviewer, "assess"),
            (self.reviewer, "approve"),
            (self.manager, "publish"),
        ]:
            self.client.force_login(actor)
            self.assertEqual(self.client.get(change).status_code, 200)
            result = self.client.post(
                path, {"action": action, "_selected_action": obj.pk, "index": 0}
            )
            self.assertEqual(result.status_code, 302)
        self.assertContains(Client().get("/en/conditions/copd/"), "New title")
        self.assertNotContains(Client().get("/ne/conditions/copd/"), "New title")
        page = Client().get("/en/library/test-learning/")
        self.assertContains(page, "Revised caption")
        self.assertContains(page, "Revised description")
        self.assertNotContains(page, "Test source")
        self.assertEqual(
            Client().get(f"/copd-media/{obj.pk}/picture/").status_code, 200
        )
        self.client.force_login(self.author)
        self.assertEqual(self.client.post(change, data).status_code, 403)
        transition(self.manager, obj.pk, "withdraw")
        self.assertEqual(
            Client().get(f"/copd-media/{obj.pk}/picture/").status_code, 404
        )
        self.assertNotContains(Client().get("/en/conditions/copd/"), "New title")
        self.assertEqual(Review.objects.filter(edition=obj).count(), 7)

    def test_contacts_and_composite_revocation(self):
        alert = self.edition("copd-flare-ups")
        contact = LearningBlock(
            edition=alert, kind="contact", heading="Test", body="Synthetic test contact"
        )
        with self.assertRaises(ValidationError):
            contact.full_clean()
        contact.verification = "Private evidence for a test"
        contact.full_clean()
        contact.save()
        leaflet = self.edition("copd-leaflet")
        with self.assertRaises(PermissionDenied):
            self.release(leaflet)
        for slug in (
            "copd-risks",
            "copd-daily-care",
            "copd-caregiver",
            "copd-flare-ups",
        ):
            self.release(self.edition(slug))
        transition(self.manager, leaflet.pk, "publish")
        page = self.client.get("/en/library/copd-leaflet/")
        self.assertContains(page, "Synthetic test contact")
        self.assertNotContains(page, contact.verification)
        self.assertContains(page, 'class="fold f', count=6)
        transition(self.manager, alert.pk, "withdraw")
        self.assertEqual(self.client.get("/en/library/copd-leaflet/").status_code, 404)
        self.assertNotContains(self.client.get("/sitemap.xml"), "copd-leaflet")

    def test_video_protected_ranges_and_language(self):
        clip = self.edition("copd-risks-video", "ne")
        base = f"/copd-media/{clip.pk}/"
        for what in ("picture", "file", "subtitles"):
            self.assertEqual(
                self.client.get(base + what + "/?preview=1").status_code, 404
            )
            self.assertEqual(self.client.get(base + what + "/").status_code, 404)
        self.release(clip)
        self.assertContains(self.client.get("/ne/conditions/copd/"), clip.title)
        self.assertNotContains(self.client.get("/en/conditions/copd/"), clip.title)
        with closing(self.client.get(base + "subtitles/")) as track:
            self.assertEqual(track["Content-Type"], "text/vtt")
            self.assertTrue(b"".join(track.streaming_content))
        part = self.client.get(base + "file/", HTTP_RANGE="bytes=4-7")
        self.assertEqual(part.status_code, 206)
        self.assertEqual(b"".join(part.streaming_content), b"ftyp")
        self.assertEqual(
            self.client.get(base + "file/", HTTP_RANGE="bytes=9000000-").status_code,
            416,
        )
        self.assertEqual(self.client.get(base + "rights/").status_code, 404)
        Edition.objects.filter(pk=clip.pk).update(review_due=timezone.localdate())
        self.assertEqual(self.client.get(base + "file/").status_code, 404)
        self.assertEqual(self.client.get(f"/files/{clip.pk}/").status_code, 404)

    def test_review_boundaries(self):
        item = self.edition("copd-risks")
        with self.assertRaises(PermissionDenied):
            transition(self.translator, item.pk, "submit")
        transition(self.author, item.pk, "submit")
        with self.assertRaises(PermissionDenied):
            transition(self.author, item.pk, "assess")
        transition(self.reviewer, item.pk, "assess")
        with self.assertRaises(PermissionDenied):
            transition(self.manager, item.pk, "approve")
        invalid = LearningBlock(
            edition=item, kind="reference", link="http://example.com"
        )
        with self.assertRaises(ValidationError):
            invalid.full_clean()
        with self.assertRaises(ValidationError):
            validate_captions(SimpleUploadedFile("a.vtt", b"not VTT"))
        clip = self.edition("copd-risks-video")
        clip.alt_text = ""
        with self.assertRaises(ValidationError):
            clip.clean()
        clip.alt_text = "test"
        clip.rights = ""
        with self.assertRaises(ValidationError):
            clip.clean()

    def test_language_preference_and_worksheet(self):
        Setting.objects.create(language="ne", home_intro="पढ्नुहोस्")
        self.assertContains(self.client.get("/ne/"), "पढ्नुहोस्")
        self.assertRedirects(self.client.get("/"), "/ne/")
        detail = self.client.get("/ne/tools/visit/?condition=pneumonia")
        self.assertContains(detail, "/en/tools/visit/?condition=pneumonia")
        self.assertContains(detail, "म निको हुँदै गर्दा")
        self.assertContains(
            self.client.get("/en/tools/visit/?condition=pneumonia&download=text"),
            "What changes should my family",
        )
        self.client.get("/en/")
        self.assertRedirects(self.client.get("/"), "/en/")

    def test_revision_preserves_published_material_and_rechecks_contacts(self):
        alert = self.edition("copd-flare-ups")
        alert.blocks.create(
            kind="contact",
            heading="Test",
            body="Synthetic facility",
            verification="test evidence",
        )
        self.release(alert)
        self.client.force_login(self.author)
        path = "/admin/hub/edition/"
        data = {"action": "revise", "_selected_action": alert.pk, "index": 0}
        self.assertEqual(self.client.post(path, data).status_code, 302)
        draft = Edition.objects.get(slug=alert.slug, language="en", version=2)
        self.assertEqual(draft.state, "draft")
        self.assertIsNone(draft.reviewer)
        self.assertEqual(draft.blocks.get(kind="contact").verification, "")
        self.assertTrue(Edition.live().filter(pk=alert.pk).exists())
        self.client.post(path, data)
        self.assertEqual(
            Edition.objects.filter(slug=alert.slug, language="en").count(), 2
        )
        transition(self.author, draft.pk, "archive")
        self.assertTrue(Edition.live().filter(pk=alert.pk).exists())

    def test_admin_playlist_pdf_upload_and_warning_note(self):
        self.client.force_login(self.author)
        common = {
            "condition": "copd",
            "language": "ne",
            "summary": "Summary",
            "overview": "Details",
            "review_due": (timezone.localdate() + timedelta(days=30)).isoformat(),
            "blocks-INITIAL_FORMS": 0,
            "blocks-TOTAL_FORMS": 0,
            "sources": "Test",
            "rights": "Test only",
        }
        for kind in ("video", "pdf"):
            data = dict(
                common,
                kind=kind,
                title=f"Test {kind}",
                slug=f"example-{kind}",
                position="3",
            )
            if kind == "video":
                clip = self.edition("copd-risks-video", "ne")
                data.update(
                    file=SimpleUploadedFile(
                        "example.mp4", clip.file.read(), "video/mp4"
                    ),
                    picture=SimpleUploadedFile(
                        "poster.jpg", clip.picture.read(), "image/jpeg"
                    ),
                    subtitles=SimpleUploadedFile(
                        "transcript.vtt", clip.subtitles.read(), "text/vtt"
                    ),
                    playlist="Teaching series",
                    duration="00:24",
                    alt_text="Demonstration",
                    caption="Poster",
                )
            else:
                data["file"] = SimpleUploadedFile("a.pdf", b"%PDF-1.7 test")
            result = self.client.post("/admin/hub/edition/add/", data)
            self.assertEqual(result.status_code, 302)
            saved = self.edition(data["slug"], "ne")
            self.release(saved)
            with closing(Client().get(f"/files/{saved.pk}/")) as download:
                self.assertEqual(download.status_code, 200)
                self.assertTrue(b"".join(download.streaming_content))
        page = Client().get("/ne/conditions/copd/")
        self.assertContains(page, "Teaching series")
        self.assertContains(page, "Test pdf")
        self.assertContains(page, "00:24")
