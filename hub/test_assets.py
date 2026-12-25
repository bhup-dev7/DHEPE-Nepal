"""Synthetic fixtures only. No HCAN documents, people or source archives needed."""

import hashlib
import json
from datetime import timedelta
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

import pillow_heif
from django.contrib.auth.models import Group, User
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.management import CommandError, call_command
from django.test import TestCase
from django.utils import timezone
from PIL import Image

from .book import derivative, fiction, index_document, release_ready, validate_reading
from .catalog import CONDITIONS
from .management.commands import import_dhepe_assets as importer
from .models import Edition, Photograph
from .reader_form import ReadingField


class Assets(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("setup_roles")
        cls.editor = User.objects.create_user("staff-editor", is_staff=True)
        cls.editor.groups.add(Group.objects.get(name="Content Editor"))
        cls.manager = User.objects.create_user("staff-manager", is_staff=True)
        cls.manager.groups.add(Group.objects.get(name="Programme Administrator"))

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "incoming"
        self.source.mkdir()
        self.enterContext(self.settings(MEDIA_ROOT=self.root / "vault"))
        self.enterContext(patch.object(importer, "ROOT", self.root))
        self.manifests({}, {})

    def manifests(self, photos, docs):
        for name, data in [("photo_selection", photos), ("education_sources", docs)]:
            (self.root / (name + ".json")).write_text(
                json.dumps(data), encoding="utf-8"
            )

    def ingest(self, mode="--draft"):
        out = StringIO()
        call_command(
            "import_dhepe_assets", "--source", str(self.source), mode, stdout=out
        )
        return out.getvalue()

    def guide(self):
        f = BytesIO()
        pages = [
            Image.new("RGB", (842, 595), c) for c in ("red", "blue", "green", "white")
        ]
        pages[0].save(
            f, format="PDF", resolution=72, save_all=True, append_images=pages[1:]
        )
        obj = Edition(
            slug="demo-guide",
            language="ne",
            title="परीक्षण",
            kind="illustrated",
            summary="Summary",
            overview="Description",
            editor=self.editor,
            file=ContentFile(f.getvalue(), name="demo.pdf"),
            condition="alcohol-dependence",
            second_condition="alcohol-related-liver-disease",
            rights="Fixture",
            review_due=timezone.localdate() + timedelta(days=20),
        )
        obj.reading = index_document(obj.file, obj.kind)
        obj.reading["panels"] = [
            dict(title="Heading", text="Body", page=(n + 1) // 3 + 1) for n in range(11)
        ]
        obj.save()
        return obj

    def test_archive_boundaries(self):
        with ZipFile(self.source / "archive.zip", "w") as archive:
            archive.writestr("../unauthorised.jpg", b"")
        with self.assertRaisesRegex(CommandError, "Unsafe"):
            self.ingest()
        self.assertFalse((self.root / "unauthorised.jpg").exists())

    def test_heic_duplicates_preserve_local_captions_and_private_schedule(self):
        pillow_heif.register_heif_opener()
        f = BytesIO()
        Image.new("RGB", (800, 600), "orange").save(f, "HEIF", quality=65)
        source = f.getvalue()
        with ZipFile(self.source / "input.zip", "w") as archive:
            archive.writestr("folder/sample.HEIC", source)
            archive.writestr("copy.heic", source)
        self.manifests(
            {
                hashlib.sha256(source).hexdigest(): dict(
                    placement="hero",
                    title="Demo",
                    title_ne="नमुना",
                    alt="Demo image",
                    alt_ne="नमुना चित्र",
                    category="training",
                )
            },
            {},
        )
        self.assertIn('"duplicate": 1', self.ingest("--dry-run"))
        self.assertFalse(Photograph.objects.exists())
        self.ingest()
        asset = Photograph.objects.get()
        self.assertEqual((asset.pixel_width, asset.pixel_height), (800, 600))
        asset.caption = "Local corrections"
        asset.save()
        self.assertIn('"existing": 1', self.ingest())
        self.assertEqual(Photograph.objects.get().caption, "Local corrections")
        url = f"/photos/{asset.pk}/320.webp?natural=1"
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(url + "&preview=1").status_code, 404)
        self.client.force_login(self.manager)
        data = b"".join(self.client.get(url + "&preview=1").streaming_content)
        self.assertEqual(Image.open(BytesIO(data)).size, (320, 240))
        self.client.logout()
        asset.approved = True
        asset.save()
        self.assertFalse(asset.approved)
        asset.starts = timezone.now() + timedelta(days=2)
        asset.permission = asset.approved = True
        asset.evidence = "Fixture"
        asset.consent = "exempt"
        asset.save()
        self.assertNotContains(self.client.get("/en/"), "Demo image")
        asset.starts = timezone.now() - timedelta(days=2)
        asset.save()
        self.assertContains(self.client.get("/en/"), "Demo image")
        asset.expires = timezone.now() - timedelta(days=1)
        asset.save()
        self.assertEqual(self.client.get(url).status_code, 404)
        asset.consent = "withdrawn"
        asset.expires = None
        asset.save()
        self.assertEqual(self.client.get(url).status_code, 404)
        asset.source_file.storage.delete(asset.source_file.name)
        self.client.force_login(self.manager)
        self.assertEqual(self.client.get(url + "&preview=1").status_code, 404)
        self.assertContains(self.client.get("/review/site/en/"), "courtyard")

    def test_preview_reading_print_and_withdrawal(self):
        obj = self.guide()
        self.assertEqual(len(obj.reading["pages"]), 4)
        route = "/review/site/en/library/demo-guide/"
        url = f"/education/{obj.pk}/panel/11/"
        download = f"/files/{obj.pk}/"
        for path in [
            route,
            url,
            url + "?preview=1",
            download,
            "/ne/library/demo-guide/",
        ]:
            self.assertEqual(self.client.get(path).status_code, 404)
        self.client.force_login(self.editor)
        resp = self.client.get(route + "?mode=easy&p=11")
        self.assertContains(resp, "Available in Nepali")
        self.assertContains(resp, "Section 11 / 11")
        self.assertIn("noindex", resp.headers["X-Robots-Tag"])
        self.assertIn("no-store", resp.headers["Cache-Control"])
        self.assertContains(
            self.client.get(route + "?print=1"), 'class="print-set landscape"'
        )
        for part in ("page/4", "thumb/2", "cover/1", "panel/11"):
            res = self.client.get(f"/education/{obj.pk}/{part}/?preview=1")
            self.assertEqual(res.status_code, 200)
            self.assertIn("no-store", res.headers["Cache-Control"])
            self.assertEqual(
                Image.open(BytesIO(b"".join(res.streaming_content))).format, "WEBP"
            )
        self.assertEqual(
            self.client.get(f"/education/{obj.pk}/panel/12/?preview=1").status_code, 404
        )
        for lang in ("en", "ne"):
            for cond in (obj.condition, obj.second_condition):
                self.assertContains(
                    self.client.get(f"/review/site/{lang}/conditions/{cond}/"),
                    "demo-guide",
                )
            self.assertNotContains(
                self.client.get(f"/review/site/{lang}/conditions/pneumonia/"),
                "demo-guide",
            )
        self.assertContains(
            self.client.get("/review/site/en/library/?mode=easy"), "demo-guide"
        )
        self.assertFalse(release_ready(obj))
        obj.reader_verified = True
        obj.release_checks = "Synthetic test only"
        self.assertTrue(release_ready(obj))
        with patch.dict("hub.book.SOURCES", {obj.reading["hash"]: "COPD"}):
            self.assertFalse(release_ready(obj))
        obj.state = "published"
        obj.save()
        self.client.logout()
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.get(url + "?preview=1").status_code, 404)
        res = self.client.get(download)
        self.assertEqual(
            hashlib.sha256(b"".join(res.streaming_content)).hexdigest(),
            obj.reading["hash"],
        )
        obj.state = "withdrawn"
        obj.save()
        for path in [download, url, "/ne/library/demo-guide/"]:
            self.assertEqual(self.client.get(path).status_code, 404)

    def test_cached_preview_is_bound_to_source(self):
        from django.http import Http404

        a = self.guide()
        derivative(a, "thumb", 1)
        a.file = ContentFile(b"different", name="other.pdf")
        with self.assertRaises(Http404):
            derivative(a, "thumb", 1)

    def test_editor_cannot_change_index_through_panel_form(self):
        obj = self.guide()
        field = ReadingField()
        field.initial_index = obj.reading
        updated = field.clean({"hash": "A", "1_title": "Corrected", "2_text": "Change"})
        self.assertEqual(updated["hash"], obj.reading["hash"])
        self.assertEqual(updated["panels"][0]["title"], "Corrected")
        self.assertEqual(updated["panels"][1]["text"], "Change")
        self.client.force_login(self.editor)
        page = self.client.get(f"/admin/hub/edition/{obj.pk}/change/")
        self.assertContains(page, 'name="reading_11_text"')
        self.assertNotContains(page, obj.reading["hash"])

    def test_story_mapping_has_no_manuscript(self):
        data = b"test fixture"
        (self.source / "sample.pdf").write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        self.manifests({}, {digest: "Patient"})
        cases = [
            (
                "Example",
                dict(
                    character=str(n),
                    opening="text",
                    visit="text",
                    learning="text",
                    reminder="text",
                ),
            )
            for n in range(7)
        ]
        with patch.object(importer, "fiction", return_value=cases):
            self.ingest()
            self.assertIn('"existing": 7', self.ingest())
        self.assertEqual(Edition.objects.count(), 7)
        for n, cond in enumerate(CONDITIONS):
            obj = Edition.objects.get(condition=cond)
            self.assertEqual(obj.reading["character"], str(n))
            self.assertFalse(obj.file)
            self.assertFalse(release_ready(obj))
            self.assertEqual(self.client.get(f"/files/{obj.pk}/").status_code, 404)
        self.client.force_login(self.editor)
        story = self.client.get("/review/site/en/library/story-pneumonia/")
        self.assertContains(story, "Illustrative fictional story")
        self.assertNotContains(story, "/review-file/")
        obj.file = ContentFile(data, name="manuscript.pdf")
        with self.assertRaises(ValidationError):
            validate_reading(obj)

    def test_reviewer_only_page_is_never_opened(self):
        from unittest.mock import MagicMock

        doc = MagicMock()
        doc.__len__.return_value = 3

        def page(i):
            self.assertIn(i, (0, 1))
            p = MagicMock()
            p.get_textpage.return_value.get_text_bounded.return_value = (
                "कथा काल्पनिक कथा पात्र"
            )
            return p

        doc.__getitem__.side_effect = page
        with patch("hub.book.pdf.PdfDocument") as source:
            source.return_value.__enter__.return_value = doc
            self.assertEqual(len(fiction(b"sample")), 7)
        self.assertEqual(
            [c.args[0] for c in doc.__getitem__.call_args_list], [0, 0, 0, 1, 1, 1, 1]
        )
