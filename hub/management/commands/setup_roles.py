from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db import transaction


class Command(BaseCommand):
    help = (
        "Synchronise standard staff groups. Super Administrators use createsuperuser."
    )

    @transaction.atomic
    def handle(self, *args, **kwargs):
        read = ["view_edition", "view_review"]
        edit = read + ["add_edition", "change_edition"]
        roles = {
            "Programme Administrator": read
            + ["publish_edition"]
            + [
                f"{action}_{model}"
                for action in ("view", "add", "change", "delete")
                for model in (
                    "programme",
                    "facility",
                    "event",
                    "setting",
                    "photograph",
                    "update",
                )
            ],
            "Clinical Reviewer": read + ["review_edition"],
            "Content Editor": edit,
            "Translation Editor": edit,
            "Feedback Manager": ["view_message", "change_message", "delete_message"],
            "Report Viewer": read + ["view_programme", "view_facility", "view_event"],
        }
        for name, perms in roles.items():
            group, _ = Group.objects.get_or_create(name=name)
            group.permissions.set(
                Permission.objects.filter(
                    content_type__app_label="hub", codename__in=perms
                )
            )
