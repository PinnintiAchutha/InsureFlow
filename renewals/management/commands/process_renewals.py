"""Management command to run local renewal automation cycle."""
from django.core.management.base import BaseCommand
from renewals.automation import run_renewal_automation_cycle


class Command(BaseCommand):
    help = "Scan upcoming renewals, dispatch local reminders, and mark lapsed renewals."

    def handle(self, *args, **options):
        result = run_renewal_automation_cycle()
        self.stdout.write(self.style.SUCCESS(f"Renewal cycle complete: {result}"))
