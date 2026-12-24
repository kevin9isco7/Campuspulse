from django.db import models

from core.models import TimeStampedModel


class Leader(TimeStampedModel):
    ROLE_CHOICES = [
        ("visionary", "Visionary Lead"),
        ("pastor", "Campus Pastor"),
        ("worship", "Worship Director"),
        ("creative", "Creative Director"),
        ("papa", "Papa"),
        ("mama", "Mama"),
        ("elder", "Elder"),
        ("ministry_advisor", "Ministry Advisor"),
        ("face_of_ministry", "Face of Ministry"),
        ("vice_chairperson", "Vice Chairperson"),
        ("secretary", "Secretary"),
        ("general_secretary", "General Secretary"),
        ("organising_secretary", "Organising Secretary"),
        ("treasurer", "Treasurer"),
        ("assistant_treasurer", "Assistant Treasurer"),
        ("mobilizer", "Mobiliser"),
        ("publicity_officer", "Publicity Officer"),
        ("discipleship_prayer", "Discipleship Coordinator / Prayer Secretary"),
        ("media", "Media Coordinator"),
        ("prayer", "Prayer Coordinator"),
        ("dance", "Dance Coordinator"),
        ("executive", "Executive Member"),
    ]
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=40, choices=ROLE_CHOICES)
    photo = models.ImageField(upload_to="leadership/", blank=True)
    photo_url = models.URLField(blank=True, help_text="Use a hosted portrait URL on Vercel instead of uploading a file.")
    biography = models.TextField(blank=True)
    responsibilities = models.TextField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    whatsapp = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    academic_year = models.CharField(max_length=20)
    current = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return f"{self.name} - {self.get_role_display()}"

    @property
    def photo_src(self):
        if self.photo_url:
            return self.photo_url
        if self.photo:
            return self.photo.url
        return ""
