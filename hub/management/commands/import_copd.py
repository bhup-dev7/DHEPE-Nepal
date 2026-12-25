import json
from datetime import timedelta
from pathlib import Path

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from hub.admin import translator
from hub.models import Edition, LearningBlock, Review


class Command(BaseCommand):
    help = "Install missing COPD teaching drafts for an existing content editor."

    def add_arguments(self, parser):
        parser.add_argument(
            "--editor",
            required=True,
            metavar="USERNAME",
            help="Exact username of an active staff Content Editor for both languages.",
        )

    @transaction.atomic
    def handle(self, *args, **opts):
        owner = User.objects.filter(
            username=opts["editor"], is_active=True, is_staff=True
        ).first()
        if not owner or not owner.has_perm("hub.add_edition") or translator(owner):
            raise CommandError(
                "Use --editor with the exact username of an active staff Content Editor "
                "for English and Nepali. EDITOR_USERNAME is a placeholder. "
                "Check Users in /admin/ and see docs/ADMIN_CONTENT_GUIDE.md for first sign-in."
            )
        count = 0
        root = Path(__file__).resolve().parents[2] / "copd"
        rows = json.loads((root / "education.json").read_text(encoding="utf-8"))
        clips = []
        for paper in rows:
            slug = paper["slug"]
            if slug not in ("copd-risks", "copd-daily-care"):
                continue
            lang = paper["language"]
            ne = lang == "ne"
            stem = slug.removeprefix("copd-") + "-" + lang

            def asset(extension, stem=stem):
                name = stem + "." + extension
                return ContentFile((root / "lessons" / name).read_bytes(), name=name)

            slides = [
                b["body"] for b in paper["blocks"] if b["kind"] in ("risk", "action")
            ]
            clips.append(
                dict(
                    slug=slug + "-video",
                    condition="copd",
                    kind="video",
                    language=lang,
                    title=("भिडियो · " if ne else "Video · ") + paper["title"],
                    summary=paper["summary"],
                    overview="\n".join(slides),
                    audience="patients",
                    position=paper["position"],
                    playlist="सीओपीडीबारे छोटा पाठ" if ne else "Short COPD lessons",
                    file=asset("mp4"),
                    picture=asset("jpg"),
                    subtitles=asset("vtt"),
                    alt_text=slides[0],
                    duration=f"00:{6 * len(slides):02d}",
                    sources=paper["sources"],
                    rights="Original DHEPE editorial slides. HCAN identity files and Lucide icons. No recorded persons or third-party footage. Check artwork and teaching content before approval.",
                    blocks=[b for b in paper["blocks"] if b["kind"] == "reference"],
                )
            )
        for row in rows + clips:
            if Edition.objects.filter(
                slug=row["slug"], language=row["language"]
            ).exists():
                continue
            blocks = row.pop("blocks")
            item = Edition(
                editor=owner,
                review_due=timezone.localdate() + timedelta(days=180),
                **row,
            )
            item.full_clean(
                exclude=[
                    "reviewer",
                    "reviewer_name",
                    "reviewed",
                    "published",
                    "updated",
                ]
            )
            item.save()
            for spec in blocks:
                block = LearningBlock(edition=item, **spec)
                block.full_clean()
                block.save()
            Review.objects.create(edition=item, actor=owner, action="draft imported")
            count += 1
        self.stdout.write(f"Added {count} drafts. No publication changes.")
