from django.db import models
from django.utils import timezone

from core.models import TimeStampedModel


class JoinRequest(TimeStampedModel):
    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("approved", "Approved"),
        ("joined", "Joined"),
        ("inactive", "Inactive"),
    ]
    full_name = models.CharField(max_length=120)
    birth_date = models.DateField(null=True, blank=True, help_text="Member's date of birth for private birthday tracking.")
    gender = models.CharField(max_length=40, blank=True)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    course_program = models.CharField(max_length=160, blank=True)
    year_of_study = models.CharField(max_length=40, blank=True)
    residence_hostel = models.CharField(max_length=120, blank=True)
    ministry_interests = models.CharField(max_length=240, blank=True)
    how_they_heard = models.CharField(max_length=160, blank=True)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    confirmation_sent_at = models.DateTimeField(null=True, blank=True, editable=False)
    last_birthday_email_year = models.PositiveIntegerField(null=True, blank=True, editable=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.full_name


class MemberLoginCode(models.Model):
    email = models.EmailField(db_index=True)
    full_name = models.CharField(max_length=120, blank=True, default="")
    birth_date = models.DateField(null=True, blank=True)
    code_hash = models.CharField(max_length=256)
    expires_at = models.DateTimeField(db_index=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    verified_at = models.DateTimeField(null=True, blank=True)
    consumed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Campus Pulse sign-in code for {self.email}"
