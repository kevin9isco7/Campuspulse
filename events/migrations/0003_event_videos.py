from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("events", "0002_event_banner_image_url_event_poster_url"),
    ]

    operations = [
        migrations.AddField(
            model_name="event",
            name="previous_video_title",
            field=models.CharField(blank=True, help_text="Title for a recap/highlight video from the previous edition.", max_length=160),
        ),
        migrations.AddField(
            model_name="event",
            name="previous_video_file",
            field=models.FileField(blank=True, help_text="Upload a local recap video only when cloud file storage is enabled.", upload_to="events/videos/"),
        ),
        migrations.AddField(
            model_name="event",
            name="previous_video_url",
            field=models.URLField(blank=True, help_text="Paste a hosted recap video URL, TikTok URL, or Cloudinary video URL."),
        ),
        migrations.AddField(
            model_name="event",
            name="event_video_title",
            field=models.CharField(blank=True, help_text="Title for the current event promo/invitation video.", max_length=160),
        ),
        migrations.AddField(
            model_name="event",
            name="event_video_file",
            field=models.FileField(blank=True, help_text="Upload a local promo video only when cloud file storage is enabled.", upload_to="events/videos/"),
        ),
        migrations.AddField(
            model_name="event",
            name="event_video_url",
            field=models.URLField(blank=True, help_text="Paste a hosted promo video URL, TikTok URL, or Cloudinary video URL."),
        ),
    ]
