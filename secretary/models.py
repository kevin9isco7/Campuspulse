from django.conf import settings
from django.db import models

from core.models import TimeStampedModel


class SecretaryDocument(TimeStampedModel):
    """Dashboard-managed document index for the General Secretary."""

    CATEGORY_CHOICES = [
        ("minutes", "Meeting minutes"),
        ("report", "Report"),
        ("attendance", "Attendance"),
        ("letter", "Letter"),
        ("policy", "Policy / constitution"),
        ("planning", "Planning document"),
        ("other", "Other"),
    ]

    title = models.CharField(max_length=180)
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES, default="minutes")
    document_date = models.DateField(null=True, blank=True)
    document_url = models.URLField(help_text="Paste a Google Drive, Cloudinary, OneDrive, or other public document link.")
    summary = models.TextField(blank=True)
    owner_role = models.CharField(max_length=120, default="General Secretary")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-document_date", "-created_at"]

    def __str__(self):
        return self.title


class MeetingNote(TimeStampedModel):
    """Structured meeting notes so ministry decisions do not disappear in chats."""

    MEETING_TYPES = [
        ("executive", "Executive meeting"),
        ("department", "Department meeting"),
        ("event", "Event planning"),
        ("general", "General fellowship"),
        ("other", "Other"),
    ]

    title = models.CharField(max_length=180)
    meeting_type = models.CharField(max_length=40, choices=MEETING_TYPES, default="general")
    meeting_date = models.DateField()
    attendees = models.TextField(blank=True, help_text="List names or roles, one per line.")
    notes = models.TextField(help_text="Main discussion notes.")
    action_items = models.TextField(blank=True, help_text="Tasks, owners, and deadlines.")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-meeting_date", "-created_at"]

    def __str__(self):
        return self.title
