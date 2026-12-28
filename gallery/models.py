from django.db import models

from core.models import TimeStampedModel
from events.models import Event


class GalleryItem(TimeStampedModel):
    CATEGORY_CHOICES = [
        ("night_encounter", "Night Encounter"),
        ("outreach", "Outreach"),
        ("colour_fest", "Colorfest"),
        ("handover", "Handover"),
        ("mission_week", "Mission Week"),
        ("bonfire", "Bonfire"),
        ("ndejje_week", "Ndejje Week"),
        ("dance_outreach", "Dance Outreach"),
        ("sunday_services", "Sunday Services"),
        ("fellowships", "Fellowships"),
        ("leadership", "Leadership"),
        ("alumni", "Alumni"),
        ("other", "Other"),
    ]
    photo = models.ImageField(upload_to="gallery/", blank=True)
    photo_url = models.URLField(blank=True, help_text="Use a hosted photo URL on Vercel instead of uploading a file.")
    caption = models.CharField(max_length=180)
    event = models.ForeignKey(Event, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateField()
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES)
    featured = models.BooleanField(default=False)

    class Meta:
        ordering = ["-featured", "-date"]

    def __str__(self):
        return self.caption

    @property
    def photo_src(self):
        if self.photo_url:
            return self.photo_url
        if self.photo:
            return self.photo.url
        return ""
