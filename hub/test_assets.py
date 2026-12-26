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

    def guide(self, language="ne"):
        f = BytesIO()
        pages = [
            Image.new("RGB", (842, 595), c) for c in ("red", "blue", "green", "white")
        ]
        pages[0].save(
            f, format="PDF", resolution=72, save_all=True, append_images=pages[1:]
        )
        obj = Edition(
            slug="demo-guide",
            language=language,
            title="परीक्षण" if language == "ne" else "Test guide in English",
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

    def test_photo_only_import_without_editor_skips_documents_and_missing_files(self):
        from .photography import pictures

        self.editor.groups.clear()
        photos = {}
        for color in ("blue", "green"):
            path = self.source / (color + ".jpg")
            Image.new("RGB", (200, 120), color).save(path)
            photos[hashlib.sha256(path.read_bytes()).hexdigest()] = dict(
                placement="hero", title=color, title_ne=color, alt=color, alt_ne=color
            )
        proof = b"not for photographic processing"
        (self.source / "proof.pdf").write_bytes(proof)
        self.manifests(photos, {hashlib.sha256(proof).hexdigest(): "COPD"})
        for _ in range(2):
            call_command(
                "import_dhepe_assets",
                "--source",
                str(self.source),
                "--draft",
                "--photos-only",
                stdout=StringIO(),
            )
        self.assertFalse(Edition.objects.exists())
        self.assertFalse(Photograph.available().exists())
        first, second = Photograph.objects.all()
        first.source_file.storage.delete(first.source_file.name)
        self.assertEqual(pictures("hero", "ne", preview=True), [second])
        with self.assertRaises(CommandError):
            self.ingest()

    def test_stage_verified_proof_then_reuse_for_editor_draft(self):
        sample = self.guide()
        with sample.file.open("rb") as stream:
            data = stream.read()
        sample.delete()
        digest = hashlib.sha256(data).hexdigest()
        self.manifests({}, {digest: "Alcohol"})
        (self.source / "proof.pdf").write_bytes(data)
        panels = [{"title": "Test", "text": "Test", "page": 1}] * 11
        index = dict(hash=digest, format="pdf", pages=[[842, 595]] * 4, panels=panels)
        with (
            patch.object(importer, "index_document", return_value=index),
            patch.object(importer, "warm"),
        ):
            self.ingest("--stage-guides")
            self.assertFalse(Edition.objects.exists())
            self.ingest()
            guide = Edition.objects.get()
            self.assertEqual(guide.file.name, f"education/{digest}/proof.pdf")
            self.assertEqual(guide.file.read(), data)
            guide.file.close()
            self.assertEqual(guide.state, "draft")
            self.assertEqual(guide.second_condition, "alcohol-related-liver-disease")
            self.assertFalse(release_ready(guide))

    def test_home_fallback_and_worksheet_follow_topic(self):
        from .catalog import DISCUSSION

        for i, lang in enumerate(("en", "ne")):
            home = self.client.get(f"/{lang}/")
            self.assertContains(home, 'class="mission-line"')
            self.assertNotContains(home, 'class="scene-list"')
            self.assertContains(home, 'class="question"', count=len(DISCUSSION))
            self.assertNotContains(home, "/photos/")
            for key, labels in DISCUSSION.items():
                url = f"/{lang}/tools/visit/?condition={key}"
                self.assertContains(home, url)
                self.assertContains(home, labels[i + 4])
                self.assertContains(
                    self.client.get(url + "&download=text"), labels[i + 4]
                )
            library = self.client.get(f"/{lang}/library/?condition=copd")
            self.assertContains(library, DISCUSSION["copd"][i + 4])
            self.assertContains(
                library, f"/{lang}/tools/visit/?condition=copd&amp;download=text"
            )
            self.assertNotContains(
                self.client.get(f"/{lang}/library/?condition=invalid"),
                'class="worksheet-prompt"',
            )

    def test_collection_links_keep_the_selected_language_and_revision(self):
        ne = self.guide()
        en = self.guide("en")
        self.client.force_login(self.editor)
        listing = self.client.get("/review/site/ne/library/?language=en")
        url = (
            f"/review/site/ne/library/demo-guide/?revision={en.pk}&edition_language=en"
        )
        self.assertContains(listing, url.replace("&", "&amp;"))
        self.assertEqual(self.client.get(url).context["study"], en)
        self.assertEqual(
            self.client.get("/review/site/ne/library/demo-guide/").context["study"], ne
        )
        self.client.logout()
        self.assertEqual(
            self.client.get(url.replace("/review/site", "")).status_code, 404
        )

    def test_gallery_paginates_available_files_and_respects_data_saver(self):
        data = BytesIO()
        Image.new("RGB", (320, 240), "green").save(data, "JPEG")
        photo = Photograph.objects.create(
            source_file=ContentFile(data.getvalue(), name="demo.jpg"),
            placement="hero",
            in_gallery=True,
            category="training",
            permission=True,
            approved=True,
            consent="exempt",
            evidence="Synthetic test",
        )
        other = BytesIO()
        Image.new("RGB", (320, 240), "red").save(other, "JPEG")
        missing = Photograph.objects.create(
            source_file=ContentFile(other.getvalue(), name="missing.jpg"),
            placement="gallery",
            category="rural",
            permission=True,
            approved=True,
            consent="exempt",
            evidence="Synthetic test",
        )
        missing.source_file.storage.delete(missing.source_file.name)
        page = self.client.get("/en/gallery/?category=invalid")
        self.assertEqual(page.context["category"], "")
        self.assertEqual(page.context["album"].paginator.count, 1)
        self.assertEqual(list(page.context["categories"]), ["training"])
        self.assertContains(page, f"/photos/{photo.pk}/")
        self.assertContains(page, f'id="photo-{photo.pk}"', count=1)
        self.assertNotContains(page, f'id="photo-{missing.pk}"')
        self.assertNotContains(self.client.get("/ne/"), 'class="visit-questions"')
        self.client.cookies["dhepe_lite"] = "1"
        self.assertNotContains(self.client.get("/en/gallery/"), "/photos/")
        self.assertContains(self.client.get("/ne/"), 'class="visit-questions"')

    def test_collection_language_filter_and_secondary_topic(self):
        guide = self.guide()
        self.assertNotContains(self.client.get("/en/conditions/"), "demo-guide")
        self.assertNotContains(self.client.get("/en/"), "?kind=illustrated")
        guide.reader_verified = True
        guide.release_checks = "Test fixture"
        guide.state = "published"
        guide.save()
        url = f"/en/library/?condition={guide.second_condition}"
        self.assertContains(self.client.get(url), "demo-guide")
        self.assertContains(self.client.get(url + "&language=auto"), "demo-guide")
        self.assertNotContains(self.client.get(url + "&language=en"), "demo-guide")
        page = self.client.get("/en/conditions/?group=liver")
        self.assertContains(page, "demo-guide")
        self.assertIn(
            page.context["formats"]["illustrated"],
            page.context["directory"][guide.second_condition]["media"],
        )
        self.assertContains(self.client.get("/en/"), "?kind=illustrated")
        self.assertContains(self.client.get("/ne/"), 'class="publication "', count=1)

    def test_section_photo_respects_release_and_gallery_removal(self):
        from .exhibit import FIELD_SELECTIONS

        data = BytesIO()
        Image.new("RGB", (240, 180), "blue").save(data, "JPEG")
        photo = Photograph.objects.create(
            original_hash=FIELD_SELECTIONS["conditions"][0],
            source_file=ContentFile(data.getvalue(), name="scene.jpg"),
            placement="gallery",
            in_gallery=True,
            alt="Screening fixture",
            alt_ne="जाँचको परीक्षण चित्र",
        )
        url = f"/photos/{photo.pk}/960.jpeg"
        self.assertNotContains(self.client.get("/en/conditions/"), url)
        self.client.force_login(self.manager)
        self.assertContains(self.client.get("/review/site/ne/conditions/"), url)
        self.assertNotContains(self.client.get("/ne/conditions/"), url)
        self.client.logout()
        photo.permission = photo.approved = True
        photo.consent = "exempt"
        photo.evidence = "Synthetic test fixture"
        photo.save()
        self.assertContains(self.client.get("/ne/conditions/"), photo.alt_ne)
        self.assertNotContains(self.client.get("/en/conditions/copd/"), url)
        photo.in_gallery = False
        photo.save()
        self.assertNotContains(self.client.get("/ne/conditions/"), url)

    def test_condition_photo_and_note_follow_topic_and_release(self):
        data = BytesIO()
        Image.new("RGB", (240, 180), "green").save(data, "JPEG")
        photo = Photograph.objects.create(
            source_file=ContentFile(data.getvalue(), name="topic.jpg"),
            placement="hero",
            destination="hypertension",
            in_gallery=True,
            note="Test slide note",
            note_ne="परीक्षण टिप्पणी",
        )
        url = "/en/conditions/hypertension/"
        self.assertNotContains(self.client.get(url), photo.note)
        photo.permission = photo.approved = True
        photo.consent = "exempt"
        photo.evidence = "Synthetic test fixture"
        photo.save()
        self.assertContains(self.client.get(url), photo.note)
        photo.topic = "type-2-diabetes"
        photo.save()
        self.assertNotContains(self.client.get(url), photo.note)
        target = "/ne/conditions/type-2-diabetes/"
        self.assertContains(self.client.get(target), photo.note_ne)
        photo.destination = photo.topic
        photo.save()
        for lang, action in (
            ("en", "Explore type 2 diabetes"),
            ("ne", "टाइप २ मधुमेहबारे पढ्नुहोस्"),
        ):
            home = self.client.get(f"/{lang}/")
            self.assertContains(home, f'data-action="{action}"')
            self.assertContains(
                home, f'data-href="/{lang}/conditions/type-2-diabetes/"'
            )
        photo.consent = "withdrawn"
        photo.approved = False
        photo.save()
        self.assertNotContains(self.client.get(target), photo.note_ne)

    def test_local_gallery_ticket_is_scoped_and_single_use(self):
        vault = self.root / "vault"
        gallery = vault / "web-review"
        gallery.mkdir(parents=True)
        data = BytesIO()
        Image.new("RGB", (240, 180), "orange").save(data, "JPEG")
        photo = Photograph.objects.create(
            source_file=ContentFile(data.getvalue(), name="local.jpg"),
            placement="hero",
            alt="Local photo fixture",
        )
        page = gallery / "en-gallery.html"
        ticket = vault / ".local-gallery-ticket"
        token = "a" * 64
        ticket.write_bytes(hashlib.sha256(token.encode()).digest())
        host = {"HTTP_HOST": "127.0.0.1:8000"}
        url = "/local-preview/"
        media = f"/photos/{photo.pk}/480.jpeg?preview=1"
        with self.settings(DEBUG=True, ALLOWED_HOSTS=["127.0.0.1"]):
            self.assertEqual(self.client.get(media, **host).status_code, 404)
            self.assertEqual(
                self.client.post(url, {"ticket": token}, **host).status_code, 302
            )
            self.assertEqual(
                self.client.post(url, {"ticket": token}, **host).status_code, 404
            )
            self.assertEqual(self.client.get(media, **host).status_code, 404)
            page.write_text(f'<a href="../{photo.source_file.name}">Photo</a>')
            self.assertContains(self.client.get("/en/", **host), photo.alt)
            self.assertEqual(self.client.get(media, **host).status_code, 200)
            self.assertEqual(
                self.client.get("/review/site/en/", **host).status_code, 404
            )
            with self.settings(DEBUG=False):
                self.assertEqual(self.client.get(media, **host).status_code, 404)
            photo.consent = "withdrawn"
            photo.save()
            self.assertEqual(self.client.get(media, **host).status_code, 404)
            self.client.post(url, {"exit": "1"}, **host)
            self.assertNotIn(
                "dhepe_local_gallery", self.client.get("/en/", **host).cookies
            )

    def test_section_upload_release_and_withdrawal(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        self.client.force_login(self.manager)
        add = "/admin/hub/photograph/add/"
        self.assertContains(self.client.get("/admin/"), add)
        self.assertContains(self.client.get(add), "Website section")
        listing = "/admin/hub/photograph/"
        payload = {
            "title": "Teaching session",
            "title_ne": "सिकाइ",
            "alt": "Materials at a teaching session",
            "alt_ne": "शैक्षिक सामग्री",
            "placement": "patients",
            "position": 1,
            "category": "education",
            "source": "Test-only source",
            "credit": "Test",
            "permission": "on",
            "consent": "exempt",
            "evidence": "Test-only evidence",
            "starts_0": "2025-01-01",
            "starts_1": "00:00:00",
            "desktop_x": 50,
            "desktop_y": 50,
            "mobile_x": 50,
            "mobile_y": 50,
            "_save": "Save",
        }
        for position, colour in enumerate(("red", "blue"), 1):
            data = BytesIO()
            Image.new("RGB", (350, 270), colour).save(data, "WEBP")
            payload["position"] = position
            payload["source_file"] = SimpleUploadedFile(
                "fixture.webp", data.getvalue(), content_type="image/webp"
            )
            response = self.client.post(add, payload)
            if response.status_code == 200:
                self.fail(response.context["adminform"].form.errors.as_text())
            self.assertRedirects(response, listing)
        photos = list(Photograph.objects.all())
        self.assertEqual(len(photos), 2)
        self.assertTrue(all(p.source_file.name.endswith(".jpg") for p in photos))
        self.assertNotContains(self.client.get("/en/patients/"), "/photos/")
        for action in ("approve", "publish"):
            self.client.post(
                listing, {"action": action, "_selected_action": [p.pk for p in photos]}
            )
        self.client.logout()
        for lang in ("en", "ne"):
            page = self.client.get(f"/{lang}/patients/")
            for photo in photos:
                self.assertContains(page, f"/photos/{photo.pk}/")
                self.assertNotContains(
                    self.client.get(f"/{lang}/gallery/"), f"/photos/{photo.pk}/"
                )
        path = f"/photos/{photos[1].pk}/480.webp?natural=1"
        self.assertEqual(self.client.get(path).status_code, 200)
        self.client.force_login(self.manager)
        self.client.post(
            listing, {"action": "unpublish", "_selected_action": photos[1].pk}
        )
        self.client.logout()
        self.assertEqual(self.client.get(path).status_code, 404)
        self.assertNotContains(
            self.client.get("/ne/patients/"), f"/photos/{photos[1].pk}/"
        )

    def test_gallery_bulk_release_and_restore(self):
        from django.urls import reverse

        def create(colour, **kwargs):
            data = BytesIO()
            Image.new("RGB", (240, 180), colour).save(data, "JPEG")
            return Photograph.objects.create(
                source_file=ContentFile(data.getvalue(), name="sample.jpg"),
                title=colour,
                **kwargs,
            )

        eligible = create("blue", permission=True, consent="exempt", evidence="Fixture")
        pending = create("green")
        withdrawn = create("red", consent="withdrawn")
        url = reverse("admin:hub_photograph_changelist")

        def apply(action, **fields):
            response = self.client.post(
                url,
                {
                    "action": action,
                    "_selected_action": [eligible.pk, pending.pk, withdrawn.pk],
                    **fields,
                },
                follow=True,
            )
            self.assertEqual(response.status_code, 200)
            eligible.refresh_from_db()
            return response

        self.client.force_login(self.editor)
        self.client.post(url, {"action": "approve", "_selected_action": eligible.pk})
        eligible.refresh_from_db()
        self.assertFalse(eligible.approved)
        self.client.force_login(self.manager)
        apply("publish")
        self.assertFalse(Photograph.available().exists())
        self.assertContains(apply("approve"), "Evidence reference missing")
        self.assertTrue(eligible.approved)
        self.assertFalse(Photograph.available().exists())
        apply("place", slot="hypertension")
        apply("include_gallery")
        apply("reorder", first_position="22")
        self.assertEqual(eligible.position, 22)
        self.assertTrue(eligible.in_gallery)
        self.assertEqual(eligible.placement, "hypertension")
        apply("publish")
        self.assertEqual(list(Photograph.available()), [eligible])
        apply("unpublish")
        self.assertTrue(eligible.approved)
        self.assertFalse(Photograph.available().exists())
        apply("archive")
        apply("restore")
        self.assertFalse(eligible.approved or eligible.archived)
        withdrawn.refresh_from_db()
        self.assertTrue(withdrawn.archived)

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
        home = self.client.get("/review/site/en/")
        self.assertNotContains(home, 'class="scene-list"')
        self.assertNotContains(home, "courtyard-")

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
