from django.db import models

from core.models import TimeStampedModel


class Testimony(TimeStampedModel):
    CATEGORY_CHOICES = [
        ("salvation", "Salvation"),
        ("healing", "Healing"),
        ("mission", "Mission"),
        ("prayer", "Prayer"),
        ("campus_life", "Campus Life"),
        ("event", "Event"),
        ("leadership", "Leadership"),
        ("personal_growth", "Personal Growth"),
    ]
    name = models.CharField(max_length=120)
    title = models.CharField(max_length=160)
    testimony = models.TextField()
    photo = models.ImageField(upload_to="testimonies/", blank=True)
    photo_url = models.URLField(blank=True, help_text="Use a hosted portrait URL on Vercel instead of uploading a file.")
    video_link = models.URLField(blank=True)
    date = models.DateField()
    approved = models.BooleanField(default=False)
    featured = models.BooleanField(default=False)
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES)

    class Meta:
        verbose_name_plural = "Testimonies"
        ordering = ["-date"]

    def __str__(self):
        return self.title

    @property
    def photo_src(self):
        if self.photo_url:
            return self.photo_url
        if self.photo:
            return self.photo.url
        return ""
