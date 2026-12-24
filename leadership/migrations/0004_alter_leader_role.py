# Generated for expanded Campus Pulse leadership role labels.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("leadership", "0003_leader_photo_url"),
    ]

    operations = [
        migrations.AlterField(
            model_name="leader",
            name="role",
            field=models.CharField(
                choices=[
                    ("visionary", "Visionary Lead"),
                    ("pastor", "Campus Pastor"),
                    ("worship", "Worship Director"),
                    ("creative", "Creative Director"),
                    ("papa", "Papa"),
                    ("mama", "Mama"),
                    ("elder", "Elder"),
                    ("secretary", "Secretary"),
                    ("treasurer", "Treasurer"),
                    ("mobilizer", "Mobilizer"),
                    ("media", "Media Coordinator"),
                    ("prayer", "Prayer Coordinator"),
                    ("dance", "Dance Coordinator"),
                    ("executive", "Executive Member"),
                ],
                max_length=40,
            ),
        ),
    ]
