from django.db import models
from django.urls import reverse

from core.models import TimeStampedModel


class Devotional(TimeStampedModel):
    STATUS_CHOICES = [("draft", "Draft"), ("published", "Published"), ("archived", "Archived")]
    title = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)
    featured_image = models.ImageField(upload_to="devotions/", blank=True)
    featured_image_url = models.URLField(blank=True, help_text="Use a hosted image URL on Vercel instead of uploading a file.")
    scripture_reference = models.CharField(max_length=120)
    scripture_text = models.TextField()
    content = models.TextField()
    author = models.CharField(max_length=120)
    publication_date = models.DateField()
    category = models.CharField(max_length=80, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    featured = models.BooleanField(default=False)

    class Meta:
        ordering = ["-publication_date"]

    def __str__(self):
        return self.title

    @property
    def featured_image_src(self):
        if self.featured_image_url:
            return self.featured_image_url
        if self.featured_image:
            return self.featured_image.url
        return ""

    def get_absolute_url(self):
        return reverse("core:devotional_detail", kwargs={"slug": self.slug})
