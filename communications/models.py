from django.db import models
from django.conf import settings

from core.models import TimeStampedModel
from members.models import JoinRequest


class ContactMessage(TimeStampedModel):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    subject = models.CharField(max_length=160)
    message = models.TextField()
    handled = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.subject


class Announcement(TimeStampedModel):
    AUDIENCE_CHOICES = [
        ("all", "All registered people"),
        ("individual", "One registered person"),
    ]

    title = models.CharField(max_length=160)
    message = models.TextField()
    audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default="all")
    recipient = models.ForeignKey(
        JoinRequest,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="announcements",
    )
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    recipient_count = models.PositiveIntegerField(default=0)
    email_sent_count = models.PositiveIntegerField(default=0)
    email_failed_count = models.PositiveIntegerField(default=0)
    push_sent_count = models.PositiveIntegerField(default=0)
    push_failed_count = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="campus_pulse_announcements",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class PushDevice(models.Model):
    PLATFORM_CHOICES = [
        ("android", "Android app"),
        ("web", "Web app"),
    ]

    member = models.ForeignKey(JoinRequest, on_delete=models.CASCADE, related_name="push_devices")
    token = models.CharField(max_length=2048, unique=True)
    platform = models.CharField(max_length=16, choices=PLATFORM_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_seen_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-last_seen_at"]
        indexes = [models.Index(fields=["member", "platform"], name="comm_push_member_platform_idx")]

    def __str__(self):
        return f"{self.member.full_name} ({self.get_platform_display()})"
