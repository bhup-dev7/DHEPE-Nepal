import tempfile
from datetime import timedelta
from xml.etree import ElementTree

from django.contrib.auth.models import Group, User
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from .admin import transition
from .models import Edition, Facility, Message, Review, validate_upload


class PortalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("setup_roles")

        def staff(role):
            u = User.objects.create_user(
                username=role, first_name="Test", is_staff=True
            )
            u.groups.add(Group.objects.get(name=role))
            return u

        cls.editor = staff("Content Editor")
        cls.clinician = staff("Clinical Reviewer")
        cls.publisher = staff("Programme Administrator")
        cls.viewer = staff("Report Viewer")
        cls.translator = staff("Translation Editor")
        cls.item = Edition.objects.create(
            editor=cls.editor,
            title="Test edition",
            slug="example",
            language="en",
            condition="copd",
            kind="pdf",
            review_due=timezone.localdate() + timedelta(days=30),
        )

    def release(self):
        for actor, key in [
            (self.editor, "submit"),
            (self.clinician, "assess"),
            (self.clinician, "approve"),
            (self.publisher, "publish"),
        ]:
            transition(actor, self.item.pk, key)

    def test_routes(self):
        tree = ElementTree.fromstring(self.client.get("/sitemap.xml").content)
        for link in tree.iter():
            if link.tag.endswith("loc"):
                self.assertEqual(self.client.get(link.text).status_code, 200, link.text)
        self.assertContains(self.client.get("/ne/"), "सजिलो भाषामा")
        self.assertContains(self.client.get("/en/search/?q=copd"), "COPD")
        self.assertEqual(self.client.get("/ne/conditions/nonsense/").status_code, 404)

    def test_header_logo_and_data_saver(self):
        for lang in ("en", "ne"):
            url = f"/{lang}/"
            page = self.client.get(url).content.decode()
            header = page.split("<header>", 1)[1].split("</header>", 1)[0]
            self.assertIn(f'class="header-brand" href="{url}"', header)
            self.assertNotIn("identity.webp", header)
            self.assertIn('src="/static/dhepe-header.webp"', header)
            self.assertIn('data-animation="/static/dhepe-header.mp4', header)
            footer = page.split("<footer", 1)[1]
            self.assertIn('src="/static/dhepe-footer.jpeg"', footer)
            self.assertIn('src="/static/hcan.webp"', footer)
            self.assertNotIn("identity.webp", footer)
            self.assertNotIn("dhepe-header.mp4", footer)

            lite = Client()
            lite.cookies["dhepe_lite"] = "1"
            response = lite.get(url)
            self.assertContains(response, "/static/dhepe-header.webp")
            self.assertNotContains(response, "/static/dhepe-header.mp4")

    def test_contact(self):
        data = {"category": "feedback", "message": "hello"}
        self.client.post("/en/contact/", data)
        self.assertFalse(Message.objects.exists())
        data["consent"] = "on"
        self.assertEqual(
            Client(enforce_csrf_checks=True).post("/en/contact/", data).status_code, 403
        )
        self.assertEqual(self.client.post("/en/contact/", data).status_code, 302)
        self.assertTrue(Message.objects.get().consent)

    def test_directory(self):
        f = Facility.objects.create(
            name="Test facility", language="ne", district="Test"
        )
        self.assertNotContains(self.client.get("/ne/facilities/"), f.name)
        f.verified = True
        with self.assertRaises(ValidationError):
            f.clean()
        f.evidence = "Test"
        f.save()
        self.assertContains(self.client.get("/ne/facilities/?district=Test"), f.name)

    def test_admin(self):
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        self.editor.set_password("one time test only")
        self.editor.save()
        self.client.post(
            "/admin/login/", {"username": self.editor.username, "password": "incorrect"}
        )
        self.assertNotIn("_auth_user_id", self.client.session)
        self.client.post(
            "/admin/login/",
            {"username": self.editor.username, "password": "one time test only"},
        )
        self.assertEqual(self.client.get("/admin/").status_code, 200)
        self.assertEqual(self.client.get("/admin/hub/message/").status_code, 403)
        self.assertEqual(self.client.get("/admin/hub/edition/add/").status_code, 200)

    def test_protection(self):
        for user, key in [
            (self.viewer, "submit"),
            (self.translator, "submit"),
            (self.editor, "approve"),
            (self.publisher, "publish"),
        ]:
            with self.assertRaises(PermissionDenied):
                transition(user, self.item.pk, key)
        transition(self.editor, self.item.pk, "submit")
        self.item.editor = self.clinician
        self.item.save(update_fields=["editor"])
        with self.assertRaises(PermissionDenied):
            transition(self.clinician, self.item.pk, "assess")

    def test_revision(self):
        for actor, key in [
            (self.editor, "submit"),
            (self.clinician, "assess"),
            (self.clinician, "return_work"),
        ]:
            transition(actor, self.item.pk, key)
        self.release()
        self.assertEqual(Review.objects.count(), 7)
        transition(self.publisher, self.item.pk, "schedule")
        self.assertFalse(Edition.live().exists())

    def test_upload(self):
        with self.assertRaises(ValidationError):
            validate_upload(SimpleUploadedFile("bad.pdf", b"wrong"))

    def test_download(self):
        with tempfile.TemporaryDirectory() as d, override_settings(MEDIA_ROOT=d):
            self.item.rights = "Synthetic test file owned by test suite"
            self.item.file = SimpleUploadedFile("example.pdf", b"%PDF-test")
            self.item.save()
            path = f"/files/{self.item.pk}/"
            self.assertEqual(self.client.get(path).status_code, 404)
            self.release()
            self.assertContains(
                self.client.get("/en/library/?kind=pdf&condition=copd"), self.item.title
            )
            self.assertNotContains(
                self.client.get("/en/library/?kind=audio"), self.item.title
            )
            self.assertContains(self.client.get("/en/library/example/"), "Test edition")
            self.assertEqual(
                b"".join(self.client.get(path).streaming_content), b"%PDF-test"
            )
            Edition.objects.update(review_due=timezone.localdate())
            self.assertEqual(self.client.get(path).status_code, 404)
            transition(self.publisher, self.item.pk, "withdraw")
            self.assertFalse(Edition.live().exists())

    def test_staff_actions(self):
        for actor, key, expected in [
            (self.editor, "submit", "submitted"),
            (self.clinician, "assess", "clinical review"),
            (self.clinician, "approve", "approved"),
            (self.publisher, "publish", "published"),
        ]:
            self.client.force_login(actor)
            page = self.client.get("/admin/hub/edition/")
            self.assertContains(page, f'value="{key}"')
            response = self.client.post(
                "/admin/hub/edition/",
                {"action": key, "_selected_action": self.item.pk, "index": "0"},
            )
            self.assertEqual(response.status_code, 302)
            self.item.refresh_from_db()
            self.assertEqual(self.item.state, expected)
        self.client.force_login(self.editor)
        self.assertEqual(
            self.client.post(
                f"/admin/hub/edition/{self.item.pk}/change/", {"title": "changed"}
            ).status_code,
            403,
        )

    def test_translation(self):
        self.client.force_login(self.translator)
        data = {
            "blocks-TOTAL_FORMS": "0",
            "blocks-INITIAL_FORMS": "0",
            "slug": "visit",
            "language": "en",
            "kind": "article",
            "title": "Test",
            "summary": "Test",
            "overview": "Test",
            "sources": "Test",
            "review_due": self.item.review_due.isoformat(),
        }
        endpoint = "/admin/hub/edition/add/"
        self.assertEqual(self.client.post(endpoint, data).status_code, 403)
        data["language"] = "ne"
        self.assertEqual(self.client.post(endpoint, data).status_code, 302)
        self.assertEqual(Edition.objects.get(language="ne").editor, self.translator)

    def test_offline_worksheet(self):
        response = self.client.get("/ne/tools/family/?download=text")
        self.assertContains(response, "पारिवारिक स्वास्थ्य कार्ययोजना")
        self.assertIn("attachment", response["Content-Disposition"])

    def test_public_design_in_both_languages(self):
        from .catalog import CONDITIONS, DISCUSSION

        self.assertEqual(set(CONDITIONS), set(DISCUSSION))
        for index, lang in enumerate(("en", "ne")):
            home = self.client.get(f"/{lang}/")
            self.assertNotContains(home, "courtyard-")
            self.assertNotContains(home, "communities-")
            self.assertNotContains(home, "family-640.webp")
            self.assertNotContains(home, 'class="scene-list"')
            self.assertContains(home, ("Proposed", "प्रस्तावित")[index], count=5)
            self.assertNotContains(home, ("Latest resources", "नयाँ सामग्री")[index])
            for key, words in DISCUSSION.items():
                self.assertContains(home, f"/static/subjects.svg#{key}")
                detail = self.client.get(f"/{lang}/conditions/{key}/")
                self.assertNotContains(detail, "copd-walk")
                self.assertContains(detail, words[4 + index])
                self.assertContains(detail, f"/{lang}/tools/visit/")
                self.assertNotContains(detail, "Test edition")

    def test_language_keeps_topic_and_search(self):
        response = self.client.get("/en/library/?condition=copd&q=visit&language=en")
        self.assertContains(response, 'href="/ne/library/?condition=copd&amp;q=visit"')
        self.assertContains(
            self.client.get("/ne/contact/?type=feedback"), 'value="feedback" selected'
        )

    def test_reviewed_resource_appears_and_disappears(self):
        self.item.kind = "article"
        self.item.featured = True
        self.item.save()
        self.release()
        self.assertContains(self.client.get("/en/"), "Featured resources")
        self.assertContains(self.client.get("/en/conditions/copd/"), self.item.title)
        self.assertNotContains(self.client.get("/ne/conditions/copd/"), self.item.title)
        transition(self.publisher, self.item.pk, "withdraw")
        self.assertNotContains(self.client.get("/en/"), self.item.title)

    @override_settings(DEBUG=False)
    def test_error_and_staff_shell(self):
        self.assertContains(
            self.client.get("/ne/missing/"), "पृष्ठ भेटिएन", status_code=404
        )
        self.assertContains(self.client.get("/admin/login/"), "staff.css")
        self.assertEqual(self.client.get("/admin/").status_code, 302)

    def test_staff_sign_in_languages(self):
        page = self.client.get("/admin/login/?language=ne")
        self.assertContains(page, "प्रयोगकर्ता नाम")
        self.assertContains(page, 'name="csrfmiddlewaretoken"')
        self.assertContains(page, 'name="password"')
        self.assertContains(self.client.get("/admin/login/"), "Username")
