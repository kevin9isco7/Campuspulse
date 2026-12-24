from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from core.models import TimeStampedModel


class LiveMeeting(TimeStampedModel):
    """Scheduled or live online ministry gathering managed by Campus Pulse.

    Django stores the ministry workflow, permissions, attendance, and content.
    A separate provider service supplies WebRTC rooms/tokens for audio, video,
    screen sharing, and real-time media.
    """

    MEETING_TYPES = [
        ("prayer", "Prayer Meeting"),
        ("fellowship", "Fellowship"),
        ("executive", "Executive Meeting"),
        ("bible_study", "Bible Study"),
        ("worship", "Worship Session"),
        ("mentorship", "Mentorship Session"),
        ("department", "Department Meeting"),
        ("leadership", "Leadership Meeting"),
        ("training", "Training"),
        ("alumni", "Alumni Meeting"),
        ("special", "Special Gathering"),
        ("other", "Other"),
    ]
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("scheduled", "Scheduled"),
        ("waiting", "Waiting"),
        ("live", "Live"),
        ("ended", "Ended"),
        ("cancelled", "Cancelled"),
    ]
    VISIBILITY_CHOICES = [
        ("public", "Public"),
        ("members", "Members Only"),
        ("executive", "Executive Only"),
        ("leaders", "Leaders Only"),
        ("department", "Department Only"),
        ("alumni", "Alumni Only"),
    ]
    RESTRICTED_MEETING_TYPES = {
        "executive": "executive",
        "leadership": "leaders",
        "department": "department",
    }

    title = models.CharField(max_length=180)
    slug = models.SlugField(unique=True, blank=True)
    short_description = models.CharField(max_length=240, blank=True)
    full_description = models.TextField(blank=True)
    meeting_type = models.CharField(max_length=40, choices=MEETING_TYPES, default="prayer")
    banner_image = models.ImageField(upload_to="pulse-live/banners/", blank=True)
    banner_image_url = models.URLField(blank=True, help_text="Use a hosted banner URL on Vercel.")
    host = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="hosted_live_meetings",
    )
    co_hosts = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="cohosted_live_meetings",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_live_meetings",
    )
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    timezone = models.CharField(max_length=80, default="Africa/Nairobi")
    room_identifier = models.CharField(max_length=160, blank=True, unique=True)
    provider_room_id = models.CharField(max_length=180, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="scheduled")
    visibility = models.CharField(max_length=30, choices=VISIBILITY_CHOICES, default="public")
    requires_authentication = models.BooleanField(default=False)
    requires_approval = models.BooleanField(default=False)
    maximum_participants = models.PositiveIntegerField(null=True, blank=True)
    allow_camera = models.BooleanField(default=True)
    allow_microphone = models.BooleanField(default=True)
    allow_screen_share = models.BooleanField(default=False)
    allow_chat = models.BooleanField(default=True)
    allow_reactions = models.BooleanField(default=True)
    allow_raise_hand = models.BooleanField(default=True)
    enable_prayer_panel = models.BooleanField(default=True)
    enable_scripture_panel = models.BooleanField(default=True)
    enable_notes = models.BooleanField(default=True)
    record_attendance = models.BooleanField(default=True)
    chat_history_enabled = models.BooleanField(default=True)
    summary = models.TextField(blank=True)
    main_scripture = models.CharField(max_length=180, blank=True)
    key_prayer_themes = models.TextField(blank=True)
    main_discussion_points = models.TextField(blank=True)
    announcements = models.TextField(blank=True)
    follow_up_actions = models.TextField(blank=True)
    next_meeting = models.CharField(max_length=180, blank=True)

    class Meta:
        ordering = ["-start_datetime"]
        indexes = [
            models.Index(fields=["status", "start_datetime"]),
            models.Index(fields=["visibility", "start_datetime"]),
            models.Index(fields=["meeting_type", "start_datetime"]),
        ]

    def __str__(self):
        return self.title

    def clean(self):
        errors = {}
        if self.start_datetime and self.end_datetime and self.end_datetime <= self.start_datetime:
            errors["end_datetime"] = "End date/time must be after the start date/time."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if self.meeting_type in self.RESTRICTED_MEETING_TYPES:
            self.visibility = self.RESTRICTED_MEETING_TYPES[self.meeting_type]
        if self.visibility in {"executive", "leaders", "department"}:
            self.requires_authentication = True
        if not self.slug:
            base_slug = slugify(self.title) or "pulse-live"
            candidate = base_slug
            counter = 2
            while LiveMeeting.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{counter}"
                counter += 1
            self.slug = candidate
        if not self.room_identifier:
            self.room_identifier = f"pulse-{self.slug}"
        return super().save(*args, **kwargs)

    @property
    def banner_src(self):
        if self.banner_image_url:
            return self.banner_image_url
        if self.banner_image:
            return self.banner_image.url
        return ""

    @property
    def is_live_now(self):
        now = timezone.now()
        return self.status == "live" and self.start_datetime <= now <= self.end_datetime

    @property
    def duration_minutes(self):
        if not self.start_datetime or not self.end_datetime:
            return 0
        return max(0, int((self.end_datetime - self.start_datetime).total_seconds() // 60))

    def get_absolute_url(self):
        return reverse("pulse_live:room", kwargs={"slug": self.slug})


class LiveMeetingReminder(TimeStampedModel):
    meeting = models.ForeignKey(LiveMeeting, on_delete=models.CASCADE, related_name="reminders")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="live_meeting_reminders")
    remind_on_site = models.BooleanField(default=True)
    remind_by_email_later = models.BooleanField(default=False)
    acknowledged = models.BooleanField(default=False)

    class Meta:
        unique_together = [("meeting", "user")]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} reminder for {self.meeting}"


class MeetingAttendance(TimeStampedModel):
    ATTENDANCE_STATUSES = [
        ("present", "Present"),
        ("late", "Late"),
        ("left_early", "Left Early"),
        ("excused", "Excused"),
        ("unknown", "Unknown"),
    ]
    ROLE_CHOICES = [
        ("host", "Host"),
        ("co_host", "Co-host"),
        ("participant", "Participant"),
        ("guest", "Guest"),
        ("observer", "Observer"),
    ]

    meeting = models.ForeignKey(LiveMeeting, on_delete=models.CASCADE, related_name="attendance_records")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    guest_name = models.CharField(max_length=120, blank=True)
    guest_email = models.EmailField(blank=True)
    joined_at = models.DateTimeField(null=True, blank=True)
    left_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.PositiveIntegerField(default=0)
    attendance_status = models.CharField(max_length=30, choices=ATTENDANCE_STATUSES, default="unknown")
    role_in_meeting = models.CharField(max_length=30, choices=ROLE_CHOICES, default="participant")
    admitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="admitted_live_participants",
    )
    awaiting_approval = models.BooleanField(default=False)

    class Meta:
        ordering = ["-joined_at", "-created_at"]
        indexes = [
            models.Index(fields=["meeting", "attendance_status"]),
            models.Index(fields=["meeting", "awaiting_approval"]),
        ]

    def __str__(self):
        person = self.user or self.guest_name or "Participant"
        return f"{person} - {self.meeting}"


class LivePrayerPoint(TimeStampedModel):
    meeting = models.ForeignKey(LiveMeeting, on_delete=models.CASCADE, related_name="prayer_points")
    title = models.CharField(max_length=120)
    content = models.TextField()
    order = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    active = models.BooleanField(default=True)
    highlighted = models.BooleanField(default=False)
    completed = models.BooleanField(default=False)

    class Meta:
        ordering = ["order", "created_at"]

    def __str__(self):
        return f"{self.meeting}: {self.title}"


class LiveScripture(TimeStampedModel):
    meeting = models.ForeignKey(LiveMeeting, on_delete=models.CASCADE, related_name="scriptures")
    reference = models.CharField(max_length=120)
    text = models.TextField()
    note = models.TextField(blank=True)
    posted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    highlighted = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference} - {self.meeting}"


class LiveChatMessage(TimeStampedModel):
    meeting = models.ForeignKey(LiveMeeting, on_delete=models.CASCADE, related_name="chat_messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    guest_name = models.CharField(max_length=120, blank=True)
    message = models.TextField()
    parent = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="replies")
    deleted_by_moderator = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["meeting", "created_at"])]

    def __str__(self):
        sender = self.sender or self.guest_name or "Guest"
        return f"{sender}: {self.message[:40]}"


class LiveReaction(TimeStampedModel):
    REACTION_CHOICES = [
        ("pray", "🙏"),
        ("fire", "🔥"),
        ("heart", "❤️"),
        ("hands", "🙌"),
        ("clap", "👏"),
    ]

    meeting = models.ForeignKey(LiveMeeting, on_delete=models.CASCADE, related_name="reactions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    guest_name = models.CharField(max_length=120, blank=True)
    reaction = models.CharField(max_length=20, choices=REACTION_CHOICES)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["meeting", "-created_at"])]

    def __str__(self):
        return f"{self.get_reaction_display()} - {self.meeting}"


class LiveRaisedHand(TimeStampedModel):
    STATUS_CHOICES = [
        ("raised", "Raised"),
        ("invited", "Invited to Speak"),
        ("lowered", "Lowered"),
    ]

    meeting = models.ForeignKey(LiveMeeting, on_delete=models.CASCADE, related_name="raised_hands")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    guest_name = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="raised")
    lowered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="lowered_live_hands",
    )
    lowered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["meeting", "status", "created_at"])]

    def __str__(self):
        person = self.user or self.guest_name or "Participant"
        return f"{person} - {self.get_status_display()}"


class LiveMeetingNote(TimeStampedModel):
    """Private notes written by one authenticated participant in a meeting."""

    meeting = models.ForeignKey(LiveMeeting, on_delete=models.CASCADE, related_name="private_notes")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="live_meeting_notes")
    content = models.TextField()

    class Meta:
        unique_together = [("meeting", "user")]
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.user} notes for {self.meeting}"


class LiveMeetingAuditLog(TimeStampedModel):
    ACTION_CHOICES = [
        ("created", "Created"),
        ("updated", "Updated"),
        ("started", "Started"),
        ("ended", "Ended"),
        ("cancelled", "Cancelled"),
        ("joined", "Joined"),
        ("left", "Left"),
        ("admitted", "Admitted"),
        ("removed", "Removed"),
        ("muted", "Muted"),
        ("camera_disabled", "Camera Disabled"),
        ("chat_disabled", "Chat Disabled"),
        ("locked", "Locked"),
        ("unlocked", "Unlocked"),
        ("provider_action", "Provider Action"),
    ]

    meeting = models.ForeignKey(LiveMeeting, on_delete=models.CASCADE, related_name="audit_logs")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=40, choices=ACTION_CHOICES)
    details = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["meeting", "-created_at"])]

    def __str__(self):
        return f"{self.meeting} - {self.get_action_display()}"


class LiveParticipantPresence(TimeStampedModel):
    """Short-lived browser presence used for direct WebRTC signaling fallback."""

    meeting = models.ForeignKey(LiveMeeting, on_delete=models.CASCADE, related_name="live_presences")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    client_id = models.CharField(max_length=120)
    display_name = models.CharField(max_length=160, blank=True)
    role = models.CharField(max_length=40, default="participant")
    last_seen = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ("meeting", "client_id")
        indexes = [
            models.Index(fields=["meeting", "last_seen"]),
            models.Index(fields=["client_id"]),
        ]

    def __str__(self):
        return f"{self.display_name or self.client_id} in {self.meeting}"


class LiveSignal(models.Model):
    """One WebRTC signaling message passed through Django HTTP polling."""

    meeting = models.ForeignKey(LiveMeeting, on_delete=models.CASCADE, related_name="webrtc_signals")
    sender_client_id = models.CharField(max_length=120)
    sender_name = models.CharField(max_length=160, blank=True)
    target_client_id = models.CharField(max_length=120)
    signal_type = models.CharField(max_length=40)
    payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(fields=["meeting", "target_client_id", "id"]),
            models.Index(fields=["meeting", "created_at"]),
        ]

    def __str__(self):
        return f"{self.signal_type} from {self.sender_client_id}"
