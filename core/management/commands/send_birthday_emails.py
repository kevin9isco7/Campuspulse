from django.core.management.base import BaseCommand

from core.birthday_emails import send_birthday_emails_for_today


class Command(BaseCommand):
    help = "Send automatic Campus Pulse birthday emails for today's registered celebrants."

    def handle(self, *args, **options):
        result = send_birthday_emails_for_today()
        self.stdout.write(
            self.style.SUCCESS(
                "Birthday email run complete: "
                f"{result['sent']} sent, {result['failed']} failed, {result['skipped']} already sent today."
            )
        )
        for error in result["errors"]:
            self.stdout.write(self.style.WARNING(error))
