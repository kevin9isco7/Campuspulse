from django.conf import settings
from django.db import models

from core.models import TimeStampedModel


class PrayerRequest(TimeStampedModel):
    STATUS_CHOICES = [
        ("new", "New"),
        ("praying", "Praying"),
        ("follow_up", "Follow-up Required"),
        ("answered", "Answered"),
        ("closed", "Closed"),
    ]
    name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    prayer_request = models.TextField()
    anonymous = models.BooleanField(default=False)
    private = models.BooleanField(default=True)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="new")
    assigned_prayer_leader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name or "Anonymous prayer request"
