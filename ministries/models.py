from django.db import models
from django.urls import reverse

from core.models import TimeStampedModel


class Ministry(TimeStampedModel):
    name = models.CharField(max_length=120)
    image = models.ImageField(upload_to="ministries/", blank=True)
    image_url = models.URLField(blank=True, help_text="Use a hosted image URL on Vercel instead of uploading a file.")
    description = models.TextField()
    purpose = models.TextField(blank=True)
    video_title = models.CharField(max_length=160, blank=True, help_text="Featured video title.")
    video_url = models.URLField(blank=True, help_text="Featured video URL. Use TikTok, YouTube, Cloudinary, Google Drive public link, or any hosted video URL.")
    video_thumbnail_url = models.URLField(blank=True, help_text="Featured video thumbnail image URL.")
    culture_video_title = models.CharField(max_length=160, blank=True, help_text="Behind-the-scenes video title.")
    culture_video_url = models.URLField(blank=True, help_text="Behind-the-scenes video URL.")
    culture_video_thumbnail_url = models.URLField(blank=True, help_text="Behind-the-scenes video thumbnail image URL.")
    growth_video_title = models.CharField(max_length=160, blank=True, help_text="Growth path / interest area video title.")
    growth_video_url = models.URLField(blank=True, help_text="Growth path / interest area video URL.")
    growth_video_thumbnail_url = models.URLField(blank=True, help_text="Growth path / interest area video thumbnail image URL.")
    show_video_section = models.BooleanField(default=True, help_text="Turn off to hide this ministry's video cards on the public site without deleting URLs.")
    coordinator = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=80, default="Open to join")
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Ministries"
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def image_src(self):
        if self.image_url:
            return self.image_url
        if self.image:
            return self.image.url
        return ""

    def get_absolute_url(self):
        return reverse("ministries:detail", kwargs={"pk": self.pk})


class MinistryInterest(TimeStampedModel):
    STATUS_CHOICES = [
        ("New", "New"),
        ("Contacted", "Contacted"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    ]

    ministry = models.ForeignKey(Ministry, on_delete=models.CASCADE, related_name="interests")
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=40, choices=STATUS_CHOICES, default="New")
    confirmation_sent_at = models.DateTimeField(null=True, blank=True, editable=False)

    def __str__(self):
        return f"{self.full_name} - {self.ministry}"
