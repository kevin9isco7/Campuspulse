from django.db import models

from core.models import TimeStampedModel


class AlumniProfile(TimeStampedModel):
    full_name = models.CharField(max_length=120)
    photo = models.ImageField(upload_to="alumni/", blank=True)
    photo_url = models.URLField(blank=True, help_text="Use a hosted portrait URL on Vercel instead of uploading a file.")
    graduation_year = models.PositiveIntegerField()
    course = models.CharField(max_length=160, blank=True)
    former_ministry_role = models.CharField(max_length=120, blank=True)
    current_profession = models.CharField(max_length=160, blank=True)
    organization = models.CharField(max_length=160, blank=True)
    location = models.CharField(max_length=160, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    whatsapp = models.CharField(max_length=40, blank=True, help_text="Use international format, for example +256700000000.")
    email = models.EmailField(blank=True)
    support_areas = models.CharField(
        max_length=255,
        blank=True,
        help_text="Example: Mentorship, Career, Prayer, Opportunities, Events",
    )
    short_biography = models.TextField(blank=True)
    testimony = models.TextField(blank=True)
    contact_visibility = models.BooleanField(default=False)
    public_profile_consent = models.BooleanField(default=False)
    public_photo_consent = models.BooleanField(default=False)
    public_testimony_consent = models.BooleanField(default=False)
    featured_alumni = models.BooleanField(default=False)

    class Meta:
        ordering = ["-featured_alumni", "-graduation_year", "full_name"]

    def __str__(self):
        return self.full_name

    @property
    def photo_src(self):
        if self.photo_url:
            return self.photo_url
        if self.photo:
            return self.photo.url
        return ""

    @property
    def whatsapp_digits(self):
        return "".join(character for character in self.whatsapp if character.isdigit())
