"""Run explicitly with python manage.py test hub.copd_browser.

Use only Django's temporary test database. No public clinical approvals are made.
"""

import os
import tempfile
from io import StringIO

from django.contrib.auth.models import Group, User
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.management import call_command
from django.test import override_settings
from playwright.sync_api import sync_playwright

from .admin import transition
from .models import Edition


class PublicLearning(StaticLiveServerTestCase):
    @classmethod
    def _make_connections_override(cls):
        # Django's default SQLite test URI uses mode=memory&cache=shared.
        # Simultaneous range, poster and caption requests need their own cursors
        # on independent connections, as they have in the development server.
        return {}

    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        settings = override_settings(MEDIA_ROOT=root.name)
        settings.enable()
        self.addCleanup(settings.disable)
        call_command("setup_roles")

        def staff(role):
            user = User.objects.create_user(
                role, first_name="Automated test", is_staff=True
            )
            user.groups.add(Group.objects.get(name=role))
            return user

        editor = staff("Content Editor")
        clinician = staff("Clinical Reviewer")
        publisher = staff("Programme Administrator")
        call_command("import_copd", editor=editor.username, stdout=StringIO())
        self.paths = []
        for obj in Edition.objects.order_by("pk"):
            if obj.layout == "urgent":
                obj.blocks.create(
                    kind="contact",
                    heading="Test",
                    body="Synthetic facility",
                    verification="Test evidence",
                )
            for actor, stage in (
                (editor, "submit"),
                (clinician, "assess"),
                (clinician, "approve"),
                (publisher, "publish"),
            ):
                transition(actor, obj.pk, stage)
            prefix = f"/{obj.language}/"
            self.paths.append(
                prefix
                + (
                    "conditions/copd/"
                    if obj.kind == "condition"
                    else f"library/{obj.slug}/"
                )
            )

    def test_public_edition_pages_and_video(self):
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            page = browser.new_page()
            page.set_default_timeout(10000)
            errors: list[str] = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on(
                "response",
                lambda response: (
                    errors.append(response.url) if response.status >= 400 else None
                ),
            )

            def until(js):
                for _ in range(100):
                    if page.evaluate(js):
                        return
                    page.wait_for_timeout(60)
                self.fail(js)

            for width in (1440, 390, 320):
                page.set_viewport_size({"width": width, "height": 900})
                for path in self.paths:
                    response = page.goto(self.live_server_url + path)
                    self.assertTrue(response and response.status == 200, path)
                    page.evaluate("document.fonts.ready")
                    self.assertTrue(
                        page.evaluate("document.body.scrollWidth<=innerWidth"),
                        (width, path),
                    )
                    self.assertEqual(page.locator("h1").count(), 1)
                    self.assertEqual(page.locator(".draft").count(), 0)
                    self.assertFalse(
                        page.evaluate(
                            "Array.from(document.images).some(i=>i.complete&&!i.naturalWidth)"
                        )
                    )
                    self.assertTrue(
                        page.evaluate(
                            "Array.from(document.querySelectorAll('a[href^=\"#\"]')).every(a=>document.getElementById(a.hash.slice(1)))"
                        ),
                        path,
                    )
            for lang in ("ne", "en"):
                page.goto(f"{self.live_server_url}/{lang}/conditions/copd/")
                self.assertEqual(page.locator(".papers a").count(), 13)
                page.locator(".redlink").click()
                self.assertTrue(page.url.endswith("#warning"))
                video = page.locator("video")
                self.assertTrue(video.evaluate("v=>v.paused"))
                video.evaluate("v=>v.play()")
                until("document.querySelector('video').currentTime>0.1")
                until("document.querySelector('video').textTracks[0]?.cues?.length===4")
                video.evaluate("v=>v.currentTime=v.duration-0.25")
                until("document.querySelector('button.next').disabled")
                self.assertTrue(video.evaluate("v=>v.paused"))
                page.locator("button.prev").click()
                self.assertTrue(page.locator("button.prev").is_disabled())
                page.locator("button.next").focus()
                page.keyboard.press("Enter")
                self.assertTrue(page.locator("button.next").is_disabled())
                video.evaluate("v=>v.play()")
                until("document.querySelector('video').textTracks[0]?.cues?.length===6")
                video.evaluate("v=>v.currentTime=v.duration-0.25")
                until("document.querySelector('video').ended")
                page.locator(".leaflink").click()
                self.assertEqual(
                    page.locator(".fold .num").all_text_contents(), list("123456")
                )
                page.locator(".lang").click()
                self.assertTrue(
                    page.url.endswith(
                        ("/en/" if lang == "ne" else "/ne/") + "library/copd-leaflet/"
                    )
                )
            self.assertFalse(errors, errors)
            browser.close()
