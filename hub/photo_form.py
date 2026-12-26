"""Placement and safe original handling for the staff photo form."""

from pathlib import Path

from django import forms
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from .catalog import CONDITIONS
from .models import Photograph
from .photography import IMAGES, decode

SPECIAL = {
    "hero": "Homepage slideshow",
    "community": "Homepage community photograph",
    "menu": "Health conditions menu",
    "copd-activity": "COPD · Activity",
    "copd-spirometry": "COPD · Spirometry",
    "copd-clean-air": "COPD · Clean air",
}


def destinations():
    from .views import MAIN

    return [
        (slug, f"{labels[0]} · {labels[1]}")
        for slug, labels in {**MAIN, **CONDITIONS}.items()
        if slug
    ]


def placements():
    return [("", "No primary section"), *SPECIAL.items(), *destinations()]


def section_path(slot):
    if slot in ("hero", "community", "menu"):
        return ""
    if slot in SPECIAL:
        return "conditions/copd/"
    if slot in CONDITIONS:
        return f"conditions/{slot}/"
    return f"{slot}/" if slot else "gallery/"


class PhotoForm(forms.ModelForm):
    source_file = forms.FileField(
        label="Upload photograph",
        help_text="JPG, PNG, WebP or HEIC, up to 30 MB. Orientation is corrected and metadata is stripped. Add replacements as new records.",
        widget=forms.FileInput(attrs={"accept": ".jpg,.jpeg,.png,.heic,.heif,.webp"}),
    )
    placement = forms.ChoiceField(
        label="Website section",
        required=False,
        choices=placements,
        help_text="Choose where to show this photo in English and Nepali. The lowest position is shown first.",
    )
    destination = forms.ChoiceField(
        label="Slideshow button links to",
        required=False,
        choices=lambda: [("", "About DHEPE Nepal"), *destinations()],
    )

    class Meta:
        model = Photograph
        fields = "__all__"
        widgets = {
            name: forms.Textarea(attrs={"rows": 2, "cols": 60})
            for name in ("caption", "caption_ne", "note", "note_ne", "evidence")
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("placement", "destination"):
            field = self.fields[name]
            current = getattr(self.instance, name)
            if current and current not in dict(field.choices):
                field.choices = [*field.choices, (current, current)]

    def clean_source_file(self):
        file = self.cleaned_data["source_file"]
        if "source_file" not in self.changed_data:
            return file
        if self.instance.pk:
            raise forms.ValidationError(
                "Archive the old record and upload a new photograph."
            )
        suffix = Path(file.name).suffix.lower()
        if suffix not in IMAGES or file.size > 30 * 1024**2:
            raise forms.ValidationError("Choose a supported photograph up to 30 MB.")
        try:
            data = decode(file.read(), suffix)
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            raise forms.ValidationError(
                "Choose a readable photograph up to 50 megapixels."
            ) from exc
        return SimpleUploadedFile("photo.jpg", data, content_type="image/jpeg")

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("placement") == "hero" and "placement" in self.changed_data:
            for name in ("caption", "caption_ne"):
                if not (cleaned.get(name) or "").strip():
                    self.add_error(name, "Supply both captions for the slideshow.")
        return cleaned
