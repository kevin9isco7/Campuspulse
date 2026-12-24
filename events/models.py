from datetime import date as date_value
from datetime import time as time_value

from django.conf import settings
from django.db import models
from django.urls import reverse

from core.models import TimeStampedModel


OFFICIAL_EVENT_OVERRIDES = {
    "freshers-picnic-hangout": {
        "date": date_value(2026, 9, 19),
        "start_time": time_value(16, 0),
        "venue": "Chapel Grounds",
    },
    "bonfire-night": {
        "date": date_value(2026, 10, 16),
        "start_time": time_value(19, 0),
        "end_time": time_value(23, 0),
        "venue": "Behind Chapel Grounds",
    },
    "campus-night-bonfire": {
        "date": date_value(2026, 10, 16),
        "start_time": time_value(19, 0),
        "end_time": time_value(23, 0),
        "venue": "Behind Chapel Grounds",
    },
}


class Event(TimeStampedModel):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("upcoming", "Upcoming"),
        ("registration_open", "Registration Open"),
        ("ongoing", "Ongoing"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]
    EVENT_TYPES = [
        ("bonfire", "Bonfire Night"),
        ("festival", "Colour Festival"),
        ("mission", "Mission Week"),
        ("worship", "Worship Night"),
        ("fellowship", "Fellowship"),
        ("service", "Sunday Service"),
        ("outreach", "Outreach"),
    ]

    title = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)
    short_description = models.CharField(max_length=240)
    full_description = models.TextField()
    event_type = models.CharField(max_length=40, choices=EVENT_TYPES)
    poster = models.ImageField(upload_to="events/posters/", blank=True)
    poster_url = models.URLField(blank=True, help_text="Use a hosted poster URL on Vercel instead of uploading a file.")
    banner_image = models.ImageField(upload_to="events/banners/", blank=True)
    banner_image_url = models.URLField(blank=True, help_text="Use a hosted banner URL on Vercel instead of uploading a file.")
    previous_video_title = models.CharField(max_length=160, blank=True, help_text="Title for a recap/highlight video from the previous edition.")
    previous_video_file = models.FileField(upload_to="events/videos/", blank=True, help_text="Upload a local recap video only when cloud file storage is enabled.")
    previous_video_url = models.URLField(blank=True, help_text="Paste a hosted recap video URL, TikTok URL, or Cloudinary video URL.")
    previous_video_thumbnail_url = models.URLField(blank=True, help_text="Paste a thumbnail image URL for the previous video card.")
    event_video_title = models.CharField(max_length=160, blank=True, help_text="Title for the current event promo/invitation video.")
    event_video_file = models.FileField(upload_to="events/videos/", blank=True, help_text="Upload a local promo video only when cloud file storage is enabled.")
    event_video_url = models.URLField(blank=True, help_text="Paste a hosted promo video URL, TikTok URL, or Cloudinary video URL.")
    event_video_thumbnail_url = models.URLField(blank=True, help_text="Paste a thumbnail image URL for the current event video card.")
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField(null=True, blank=True)
    venue = models.CharField(max_length=160)
    registration_deadline = models.DateField(null=True, blank=True)
    registration_required = models.BooleanField(default=False)
    maximum_participants = models.PositiveIntegerField(null=True, blank=True)
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default="draft")
    featured_event = models.BooleanField(default=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ["-featured_event", "date"]

    def __str__(self):
        return self.title

    @property
    def poster_src(self):
        if self.poster_url:
            return self.poster_url
        if self.poster:
            return self.poster.url
        return ""

    @property
    def banner_image_src(self):
        if self.banner_image_url:
            return self.banner_image_url
        if self.banner_image:
            return self.banner_image.url
        return ""

    @property
    def previous_video_src(self):
        if self.previous_video_url:
            return self.previous_video_url
        if self.previous_video_file:
            return self.previous_video_file.url
        return ""

    @property
    def event_video_src(self):
        if self.event_video_url:
            return self.event_video_url
        if self.event_video_file:
            return self.event_video_file.url
        return ""

    @property
    def official_schedule(self):
        return OFFICIAL_EVENT_OVERRIDES.get(self.slug, {})

    @property
    def public_date(self):
        return self.official_schedule.get("date", self.date)

    @property
    def public_start_time(self):
        return self.official_schedule.get("start_time", self.start_time)

    @property
    def public_end_time(self):
        return self.official_schedule.get("end_time", self.end_time)

    @property
    def public_venue(self):
        return self.official_schedule.get("venue", self.venue)

    @property
    def countdown_target_iso(self):
        if not self.public_date or not self.public_start_time:
            return ""
        return f"{self.public_date.isoformat()}T{self.public_start_time.strftime('%H:%M:%S')}+03:00"

    def get_absolute_url(self):
        return reverse("events:detail", kwargs={"slug": self.slug})


class EventRegistration(TimeStampedModel):
    STATUS_CHOICES = [
        ("new", "New"),
        ("approved", "Approved"),
        ("contacted", "Contacted"),
        ("cancelled", "Cancelled"),
    ]

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="new")
    confirmation_sent_at = models.DateTimeField(null=True, blank=True, editable=False)

    def __str__(self):
        return f"{self.full_name} - {self.event}"
