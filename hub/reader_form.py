"""Staff edit only narrative fields, never file hashes, geometry or page ordering."""

from copy import deepcopy

from django import forms
from django.utils.html import format_html, format_html_join

STORY_LABELS = {
    "character": "Fictional character and age",
    "opening": "At first",
    "visit": "Care and treatment",
    "learning": "What happened next",
    "reminder": "Key reminder",
}


class ReadingWidget(forms.Widget):
    def value_from_datadict(self, data, files, name):
        return {
            k.removeprefix(name + "_"): data[k]
            for k in data
            if k.startswith(name + "_")
        }

    def render(self, name, value, attrs=None, renderer=None):
        value = value or {}
        controls = []
        if "panels" in value:
            for n, panel in enumerate(value["panels"], 1):
                for key in ("title", "text"):
                    controls.append(
                        (
                            f"{n}_{key}",
                            f"Page {panel['page']} · Section {n} · {key}",
                            panel.get(key, ""),
                        )
                    )
        else:
            controls = [
                (key, label, value.get(key, "")) for key, label in STORY_LABELS.items()
            ]
        if not controls:
            return format_html(
                "<p>{}</p>",
                "Check the page previews and supply equivalent accessible text in Overview.",
            )
        return format_html_join(
            "",
            '<p><label for="{}">{}</label><textarea id="{}" name="{}" rows="{}" cols="55" dir="auto">{}</textarea></p>',
            (
                (
                    f"id_{name}_{key}",
                    label,
                    f"id_{name}_{key}",
                    f"{name}_{key}",
                    2 if key.endswith("title") or key == "character" else 5,
                    text,
                )
                for key, label, text in controls
            ),
        )

    def id_for_label(self, id_):
        return ""


class ReadingField(forms.Field):
    widget = ReadingWidget

    def __init__(self, **kwargs):
        super().__init__(
            required=False,
            label="Story or section text",
            help_text="For new stories, complete all five fields. For guides, upload and save the PDF first, then check each recognised panel against its artwork.",
        )
        self.initial_index = {}

    def bound_data(self, data, initial):
        return self.merge(data or {})

    def merge(self, data):
        target = deepcopy(self.initial_index)
        if "panels" in target:
            for n, panel in enumerate(target["panels"], 1):
                for key in ("title", "text"):
                    if f"{n}_{key}" in data:
                        panel[key] = data[f"{n}_{key}"].strip()
        elif any(data.get(k) for k in STORY_LABELS) or "character" in target:
            for key in STORY_LABELS:
                if key in data:
                    target[key] = data[key].strip()
        return target

    def to_python(self, value):
        return self.merge(value or {})
