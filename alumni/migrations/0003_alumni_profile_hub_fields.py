from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("alumni", "0002_alumniprofile_photo_url"),
    ]

    operations = [
        migrations.AddField(
            model_name="alumniprofile",
            name="course",
            field=models.CharField(blank=True, max_length=160),
        ),
        migrations.AddField(
            model_name="alumniprofile",
            name="email",
            field=models.EmailField(blank=True, max_length=254),
        ),
        migrations.AddField(
            model_name="alumniprofile",
            name="location",
            field=models.CharField(blank=True, max_length=160),
        ),
        migrations.AddField(
            model_name="alumniprofile",
            name="organization",
            field=models.CharField(blank=True, max_length=160),
        ),
        migrations.AddField(
            model_name="alumniprofile",
            name="phone",
            field=models.CharField(blank=True, max_length=40),
        ),
        migrations.AddField(
            model_name="alumniprofile",
            name="public_photo_consent",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="alumniprofile",
            name="public_profile_consent",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="alumniprofile",
            name="public_testimony_consent",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="alumniprofile",
            name="support_areas",
            field=models.CharField(
                blank=True,
                help_text="Example: Mentorship, Career, Prayer, Opportunities, Events",
                max_length=255,
            ),
        ),
    ]
