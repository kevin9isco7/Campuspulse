from django.utils import timezone

from .models import Devotional


def publish_due_devotions():
    """Publish scheduled devotions whose publication time has passed."""
    now = timezone.now()
    due_devotions = list(
        Devotional.objects.filter(status="scheduled", scheduled_for__lte=now).only("id", "scheduled_for")
    )
    for devotional in due_devotions:
        devotional.status = "published"
        devotional.publication_date = timezone.localtime(devotional.scheduled_for).date()
        devotional.save(update_fields=["status", "publication_date", "updated_at"])
    return {"published": len(due_devotions)}
