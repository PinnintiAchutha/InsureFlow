"""Management command to expire overdue active policies."""
from django.core.management.base import BaseCommand
from policies.services import expire_overdue_policies


class Command(BaseCommand):
    help = "Mark active policies past their end_date as EXPIRED."

    def handle(self, *args, **options):
        count = expire_overdue_policies()
        self.stdout.write(self.style.SUCCESS(f"Expired {count} overdue policies."))
