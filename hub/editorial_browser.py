"""Exercise the CMS with private test storage and synthetic, non-clinical images."""

import os
import tempfile
from datetime import timedelta
from io import BytesIO

from django.contrib.auth.models import Group, User
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone
from PIL import Image
from playwright.sync_api import sync_playwright

from .models import Photograph


class Editorial(StaticLiveServerTestCase):
    @classmethod
    def _make_connections_override(cls):
        return {}

    def test_scheduled_story_and_viewer(self):
        with tempfile.TemporaryDirectory() as root, override_settings(MEDIA_ROOT=root):
            call_command("setup_roles")
            manager = User.objects.create_user(username="test-release", is_staff=True)
            manager.groups.add(Group.objects.get(name="Programme Administrator"))
            self.client.force_login(manager)
            for n, color in enumerate(("yellow", "blue", "red", "green")):
                data = BytesIO()
                Image.new("RGB", (600, 480), color).save(data, "PNG")
                resp = self.client.post(
                    "/admin/hub/photograph/add/",
                    dict(
                        source_file=SimpleUploadedFile(
                            f"{n}.png", data.getvalue(), content_type="image/png"
                        ),
                        title=f"Test frame {n}",
                        title_ne=f"परीक्षण {n}",
                        alt="Test",
                        alt_ne="चित्र",
                        credit="Test",
                        source="Django test fixture",
                        consent="exempt",
                        evidence="No persons in image",
                        permission="on",
                        approved="on",
                        position=n + 1,
                        placement="hero" if n < 2 else "gallery",
                        starts_0=(timezone.localdate() - timedelta(days=1)).isoformat(),
                        starts_1="12:00:00",
                        desktop_x=50,
                        desktop_y=50,
                        mobile_x=30,
                        mobile_y=60,
                        _save="Save",
                    ),
                )
                self.assertEqual(
                    resp.status_code,
                    302,
                    resp.context["adminform"].form.errors if resp.context else None,
                )
            for lang in ("en", "ne"):
                resp = self.client.post(
                    "/admin/hub/update/add/",
                    dict(
                        title="Scheduled text " + lang,
                        language=lang,
                        category="story",
                        summary="Test copy",
                        body="Test only",
                        slug="notice",
                        picture=Photograph.objects.first().pk,
                        consent_record="Not a real story",
                        status="released",
                        starts_0=(timezone.localdate() + timedelta(days=1)).isoformat(),
                        starts_1="12:00:00",
                        _save="Save",
                    ),
                )
                self.assertEqual(
                    resp.status_code,
                    302,
                    resp.context["adminform"].form.errors if resp.context else None,
                )
                self.assertNotContains(self.client.get(f"/{lang}/"), "Scheduled text")
            with sync_playwright() as pl:
                browser = pl.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
                page = browser.new_page(has_touch=True)
                page.set_default_timeout(5000)
                for lang, width in (("ne", 390), ("en", 1440)):
                    page.set_viewport_size({"width": width, "height": 860})
                    page.goto(f"{self.live_server_url}/{lang}/")
                    page.locator('[data-step="1"]').click()
                    self.assertTrue(
                        page.locator(".scene-list figure").last.is_visible()
                    )
                    self.assertEqual(
                        page.locator(".scene-list figure").first.is_visible(), False
                    )
                    page.goto(f"{self.live_server_url}/{lang}/gallery/")
                    page.locator("a.zoom").first.tap()
                    page.keyboard.press("ArrowRight")
                    self.assertIn(
                        "2 / 2", page.locator("#viewer figcaption").inner_text()
                    )
                    page.keyboard.press("Escape")
                    self.assertFalse(page.locator("#viewer").is_visible())
                browser.close()
            Photograph.objects.update(archived=True)
            self.assertNotContains(self.client.get("/ne/"), "data-step=")
