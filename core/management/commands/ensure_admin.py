import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create or update the dashboard superuser from ADMIN_EMAIL and ADMIN_PASSWORD."

    def handle(self, *args, **options):
        email = os.getenv("ADMIN_EMAIL", "admin@campuspulse.org").strip()
        password = os.getenv("ADMIN_PASSWORD", "").strip()

        if not password:
            raise CommandError("Set ADMIN_PASSWORD before running ensure_admin.")

        User = get_user_model()
        user, _ = User.objects.update_or_create(
            username=email,
            defaults={
                "email": email,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        user.set_password(password)
        user.save(update_fields=["email", "is_staff", "is_superuser", "password"])
        self.stdout.write(self.style.SUCCESS(f"Dashboard admin ready: {email}"))
