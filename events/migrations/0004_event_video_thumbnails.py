from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("events", "0003_event_videos"),
    ]

    operations = [
        migrations.AddField(
            model_name="event",
            name="previous_video_thumbnail_url",
            field=models.URLField(blank=True, help_text="Paste a thumbnail image URL for the previous video card."),
        ),
        migrations.AddField(
            model_name="event",
            name="event_video_thumbnail_url",
            field=models.URLField(blank=True, help_text="Paste a thumbnail image URL for the current event video card."),
        ),
    ]
