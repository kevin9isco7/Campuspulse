from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import models


CONTENT_BLOCK_CACHE_KEY = "campus_pulse_content_blocks"
MERCH_INTERNAL_PRICES = {
    "shirt": 30000,
    "jumper": 40000,
    "hoodie": 40000,
}


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SiteSetting(TimeStampedModel):
    ministry_name = models.CharField(max_length=120, default="Campus Pulse")
    institution = models.CharField(max_length=160, default="Christian Union - Ndejje University")
    slogan = models.CharField(max_length=80, default="POTTER'S TIME")
    scripture_reference = models.CharField(max_length=80, default="1 Timothy 4:12")
    semester_theme = models.CharField(max_length=120, default="Kingdom Alignment")
    scripture_of_week = models.CharField(max_length=160, default="1 Timothy 4:12")
    phone = models.CharField(max_length=40, blank=True)
    whatsapp = models.CharField(max_length=40, blank=True)
    whatsapp_group_url = models.URLField(
        blank=True,
        help_text="Paste the Campus Pulse WhatsApp group invite link used by the floating chat button.",
    )
    email = models.EmailField(blank=True)
    instagram = models.URLField(blank=True)
    tiktok = models.URLField(blank=True)
    facebook = models.URLField(blank=True)
    youtube = models.URLField(blank=True)
    footer_text = models.CharField(max_length=200, default="Raising a generation for Kingdom impact.")
    logo = models.ImageField(upload_to="settings/", blank=True)
    logo_url = models.URLField(blank=True, help_text="Use this on Vercel instead of uploading a logo file.")
    favicon = models.ImageField(upload_to="settings/", blank=True)
    favicon_url = models.URLField(blank=True, help_text="Use this on Vercel instead of uploading a favicon file.")

    class Meta:
        verbose_name = "Website setting"
        verbose_name_plural = "Website settings"

    def __str__(self):
        return self.ministry_name

    @property
    def logo_src(self):
        if self.logo_url:
            return self.logo_url
        if self.logo:
            return self.logo.url
        return ""

    @property
    def favicon_src(self):
        if self.favicon_url:
            return self.favicon_url
        if self.favicon:
            return self.favicon.url
        return ""

    @classmethod
    def load(cls):
        return cls.objects.first() or cls()


class PulseItem(TimeStampedModel):
    LABEL_CHOICES = [
        ("NEXT GATHERING", "Next Gathering"),
        ("CURRENT THEME", "Current Theme"),
        ("SCRIPTURE", "Scripture"),
        ("UP NEXT", "Up Next"),
    ]
    label = models.CharField(max_length=40, choices=LABEL_CHOICES)
    title = models.CharField(max_length=120)
    detail = models.CharField(max_length=160, blank=True)
    image_url = models.URLField(blank=True, help_text="Upload an image or paste its hosted image URL.")
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "label"]

    def __str__(self):
        return f"{self.label}: {self.title}"


class MerchandiseItem(TimeStampedModel):
    CATEGORY_CHOICES = [
        ("shirt", "Shirt"),
        ("jumper", "Jumper"),
        ("hoodie", "Hoodie"),
        ("cap", "Cap"),
        ("other", "Other"),
    ]

    name = models.CharField(max_length=120)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="shirt")
    price_display = models.CharField(max_length=60, blank=True, help_text="Example: UGX 35,000 or To be announced")
    image_url = models.URLField(blank=True, help_text="Paste a hosted product image URL.")
    front_image_url = models.URLField(blank=True, help_text="Paste the hosted front-view product image URL.")
    back_image_url = models.URLField(blank=True, help_text="Paste the hosted back-view product image URL.")
    description = models.TextField(blank=True)
    available_sizes = models.CharField(max_length=120, default="S, M, L, XL")
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name

    @property
    def front_src(self):
        return self.front_image_url or self.image_url

    @property
    def back_src(self):
        return self.back_image_url


class MerchandiseOrder(TimeStampedModel):
    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("confirmed", "Confirmed"),
        ("fulfilled", "Fulfilled"),
        ("cancelled", "Cancelled"),
    ]
    COLOR_CHOICES = [
        ("black", "Black"),
        ("white", "White"),
        ("grey", "Grey"),
        ("peach", "Peach"),
    ]

    item = models.ForeignKey(MerchandiseItem, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")
    full_name = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40)
    color = models.CharField(max_length=20, choices=COLOR_CHOICES, default="black")
    size = models.CharField(max_length=20, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="new")
    confirmation_sent_at = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        item_name = self.item.name if self.item else "Merch item"
        return f"{self.full_name} - {item_name}"

    @property
    def internal_unit_price(self):
        category = self.item.category if self.item else ""
        return MERCH_INTERNAL_PRICES.get(category, 0)

    @property
    def internal_total_amount(self):
        return self.internal_unit_price * (self.quantity or 1)

    @property
    def payment_state(self):
        if self.status in {"confirmed", "fulfilled"}:
            return "Paid / confirmed"
        if self.status == "cancelled":
            return "Cancelled"
        return "Pending payment"


class BirthdayCelebrant(TimeStampedModel):
    """Campus Pulse member shown in the homepage birthday celebration section."""

    leader_profile = models.ForeignKey(
        "leadership.Leader",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="birthday_celebrants",
        help_text="Choose an existing leader to reuse their name, role, photo, email, WhatsApp, and phone details.",
    )
    full_name = models.CharField(
        max_length=120,
        blank=True,
        help_text="Leave blank when using a leader profile; it will be filled automatically.",
    )
    email = models.EmailField(blank=True, help_text="Birthday email will be sent here automatically on the birthday.")
    birth_date = models.DateField(help_text="Use the real day and month. The year is only used for storing the date.")
    photo_url = models.URLField(blank=True, help_text="Paste a hosted portrait or birthday image URL.")
    ministry_role = models.CharField(max_length=120, blank=True)
    celebration_note = models.TextField(
        blank=True,
        help_text="Short message shown on the homepage, for example: 'Thank you for serving with joy.'",
    )
    gift_phone = models.CharField(
        max_length=40,
        blank=True,
        help_text="Optional WhatsApp or phone number for birthday gifts. Only shown publicly when public contact is allowed.",
    )
    allow_public_birthday_contact = models.BooleanField(
        default=False,
        help_text="Only turn this on if the celebrant has agreed that visitors can contact them directly for birthday messages and gifts.",
    )
    last_birthday_email_year = models.PositiveIntegerField(null=True, blank=True, editable=False)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "full_name"]

    def __str__(self):
        return self.full_name or (self.leader_profile.name if self.leader_profile_id else "Birthday celebrant")

    def clean(self):
        super().clean()
        if not self.leader_profile_id and not self.full_name:
            raise ValidationError({"full_name": "Add a name or choose an existing leader profile."})

    def sync_leader_details(self):
        """Reuse the public leader profile for birthday celebration details."""
        if not self.leader_profile_id:
            return
        leader = self.leader_profile
        self.full_name = leader.name
        if leader.email:
            self.email = leader.email
        if leader.photo_src:
            self.photo_url = leader.photo_src
        role_label = leader.get_role_display()
        if role_label:
            self.ministry_role = role_label
        contact_phone = leader.whatsapp or leader.phone
        if contact_phone:
            self.gift_phone = contact_phone

    def save(self, *args, **kwargs):
        self.sync_leader_details()
        return super().save(*args, **kwargs)

    @property
    def birthday_label(self):
        return self.birth_date.strftime("%B %d")

    @property
    def whatsapp_digits(self):
        digits = "".join(character for character in self.gift_phone if character.isdigit())
        if digits.startswith("0") and len(digits) >= 10:
            return f"256{digits[1:]}"
        return digits


class BirthdayGift(TimeStampedModel):
    """Gift, reward, or celebration message submitted for a birthday celebrant."""

    GIFT_TYPE_CHOICES = [
        ("message", "Birthday message"),
        ("airtime", "Airtime"),
        ("mobile_money", "Mobile money"),
        ("cake", "Cake or snack"),
        ("gift", "Physical gift"),
        ("prayer", "Prayer blessing"),
        ("other", "Other"),
    ]
    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]

    celebrant = models.ForeignKey(BirthdayCelebrant, on_delete=models.CASCADE, related_name="gifts")
    giver_name = models.CharField(max_length=120)
    giver_phone = models.CharField(max_length=40)
    giver_email = models.EmailField(blank=True)
    gift_type = models.CharField(max_length=30, choices=GIFT_TYPE_CHOICES, default="message")
    message = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="new")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.giver_name} for {self.celebrant.full_name}"


class GameScore(TimeStampedModel):
    """Website-only game score tracked for dashboard review and rewards."""

    GAME_CHOICES = [
        ("verse_rush", "Verse Rush"),
        ("memory_chain", "Memory Chain"),
        ("scripture_cipher", "Scripture Cipher"),
        ("mission_logic", "Mission Logic"),
        ("pulse_grid", "Pulse Grid"),
        ("word_lock", "Word Lock"),
        ("snakes_ladders", "Snakes & Ladders"),
        ("ludo", "Ludo"),
        ("block_blast", "Block Blast"),
    ]
    END_REASON_CHOICES = [
        ("completed", "Completed"),
        ("page_left", "Page left"),
        ("time_up", "Time up"),
        ("manual_submit", "Manual submit"),
    ]
    REWARD_STATUS_CHOICES = [
        ("pending", "Pending review"),
        ("selected", "Selected for reward"),
        ("rewarded", "Rewarded"),
        ("disqualified", "Disqualified"),
    ]

    game = models.CharField(max_length=40, choices=GAME_CHOICES, default="verse_rush")
    attempt_id = models.CharField(max_length=80, unique=True, null=True, blank=True)
    player_name = models.CharField(max_length=80)
    score = models.PositiveIntegerField(default=0)
    streak = models.PositiveIntegerField(default=0)
    questions_answered = models.PositiveIntegerField(default=0)
    duration_seconds = models.PositiveIntegerField(default=0)
    ended_reason = models.CharField(max_length=30, choices=END_REASON_CHOICES, default="completed")
    reward_status = models.CharField(max_length=30, choices=REWARD_STATUS_CHOICES, default="pending")
    is_public = models.BooleanField(default=True, help_text="Show this score on the public leaderboard.")
    notes = models.TextField(blank=True, help_text="Admin notes about prizes, verification, or follow-up.")

    class Meta:
        ordering = ["-score", "created_at"]
        indexes = [
            models.Index(fields=["game", "-score"]),
            models.Index(fields=["reward_status"]),
        ]

    def __str__(self):
        return f"{self.player_name} - {self.score} pts"


class GameRoom(TimeStampedModel):
    """Small, share-by-code rooms for live two-player browser games."""

    GAME_CHOICES = [
        ("snakes_ladders", "Snakes & Ladders"),
        ("ludo", "Ludo"),
        ("block_blast", "Block Blast"),
    ]
    STATUS_CHOICES = [
        ("waiting", "Waiting for player"),
        ("playing", "In progress"),
        ("finished", "Finished"),
    ]

    code = models.CharField(max_length=8, unique=True)
    game = models.CharField(max_length=40, choices=GAME_CHOICES)
    host_name = models.CharField(max_length=80)
    guest_name = models.CharField(max_length=80, blank=True)
    host_token_hash = models.CharField(max_length=64)
    guest_token_hash = models.CharField(max_length=64, blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="waiting")
    state = models.JSONField(default=dict)
    revision = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "-created_at"])]

    def __str__(self):
        return f"{self.get_game_display()} room {self.code}"


class ContentBlock(models.Model):
    """Editable page copy and media URLs used by public templates.

    Use dashboard labels and page grouping to keep non-developers away from
    template/source edits while still making the site copy flexible.
    """

    SHORT_TEXT = "short_text"
    LONG_TEXT = "long_text"
    URL = "url"

    CONTENT_TYPE_CHOICES = [
        (SHORT_TEXT, "Short text"),
        (LONG_TEXT, "Long text"),
        (URL, "Image or link URL"),
    ]

    page = models.CharField(max_length=80, default="Global")
    key = models.CharField(max_length=140, unique=True)
    label = models.CharField(max_length=160)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES, default=SHORT_TEXT)
    value = models.TextField(blank=True)
    help_text = models.CharField(max_length=255, blank=True)
    display_order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["page", "display_order", "label"]
        verbose_name = "Page content block"
        verbose_name_plural = "Page content blocks"

    def __str__(self):
        return f"{self.page}: {self.label}"

    def save(self, *args, **kwargs):
        cache.delete(CONTENT_BLOCK_CACHE_KEY)
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        cache.delete(CONTENT_BLOCK_CACHE_KEY)
        return super().delete(*args, **kwargs)

    @classmethod
    def value_for(cls, key, default=""):
        blocks = cache.get(CONTENT_BLOCK_CACHE_KEY)
        if blocks is None:
            blocks = dict(cls.objects.values_list("key", "value"))
            cache.set(CONTENT_BLOCK_CACHE_KEY, blocks, 300)
        value = blocks.get(key)
        if value == "" or value is None:
            return default
        return value

