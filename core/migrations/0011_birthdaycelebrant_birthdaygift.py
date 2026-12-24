from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0010_gamescore_more_game_choices"),
    ]

    operations = [
        migrations.CreateModel(
            name="BirthdayCelebrant",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("full_name", models.CharField(max_length=120)),
                ("birth_date", models.DateField(help_text="Use the real day and month. The year is only used for storing the date.")),
                ("photo_url", models.URLField(blank=True, help_text="Paste a hosted portrait or birthday image URL.")),
                ("ministry_role", models.CharField(blank=True, max_length=120)),
                (
                    "celebration_note",
                    models.TextField(
                        blank=True,
                        help_text="Short message shown on the homepage, for example: 'Thank you for serving with joy.'",
                    ),
                ),
                (
                    "gift_phone",
                    models.CharField(
                        blank=True,
                        help_text="Optional contact number for gift coordination. Keep blank if gifts should go through admins.",
                        max_length=40,
                    ),
                ),
                ("is_active", models.BooleanField(default=True)),
                ("display_order", models.PositiveIntegerField(default=0)),
            ],
            options={
                "ordering": ["display_order", "full_name"],
            },
        ),
        migrations.CreateModel(
            name="BirthdayGift",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("giver_name", models.CharField(max_length=120)),
                ("giver_phone", models.CharField(max_length=40)),
                ("giver_email", models.EmailField(blank=True, max_length=254)),
                (
                    "gift_type",
                    models.CharField(
                        choices=[
                            ("message", "Birthday message"),
                            ("airtime", "Airtime"),
                            ("mobile_money", "Mobile money"),
                            ("cake", "Cake or snack"),
                            ("gift", "Physical gift"),
                            ("prayer", "Prayer blessing"),
                            ("other", "Other"),
                        ],
                        default="message",
                        max_length=30,
                    ),
                ),
                ("message", models.TextField(blank=True)),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("new", "New"),
                            ("contacted", "Contacted"),
                            ("delivered", "Delivered"),
                            ("cancelled", "Cancelled"),
                        ],
                        default="new",
                        max_length=30,
                    ),
                ),
                (
                    "celebrant",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="gifts",
                        to="core.birthdaycelebrant",
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
    ]
