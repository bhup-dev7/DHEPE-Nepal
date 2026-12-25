import csv
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError

from hub.models import Photograph


class Command(BaseCommand):
    help = (
        "Read private/photo-inbox/photos.csv and import only unapproved draft images."
    )

    def handle(self, **options):
        root = Path(settings.MEDIA_ROOT) / "photo-inbox"
        root.mkdir(parents=True, exist_ok=True)
        path = root / "photos.csv"
        fields = "title,title_ne,alt,alt_ne,source,credit,placement".split(",")
        if not path.is_file() or path.is_symlink():
            raise CommandError("Add photos.csv to the private photo-inbox.")
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = csv.DictReader(f)
            if not set(fields + ["filename"]).issubset(rows.fieldnames or []):
                raise CommandError("Expected filename," + ",".join(fields))
            for n, row in enumerate(rows, 2):
                p = root / (row["filename"] or "")
                if (
                    not p.is_file()
                    or p.resolve().parent != root.resolve()
                    or p.is_symlink()
                ):
                    raise CommandError(f"Row {n}: invalid local filename")
                with p.open("rb") as source:
                    obj = Photograph(
                        source_file=File(source, name=p.name),
                        **{k: (row[k] or "").strip() for k in fields},
                    )
                    try:
                        obj.full_clean()
                        obj.save()
                    except ValidationError as exc:
                        if "Duplicate photograph." in exc.messages:
                            self.stdout.write(f"Duplicate skipped at {n}")
                            continue
                        raise CommandError(f"Row {n}: {exc}") from exc
                    self.stdout.write(f"Draft {obj.pk}")
