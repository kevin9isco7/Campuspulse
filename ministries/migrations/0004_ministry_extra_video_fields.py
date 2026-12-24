from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("ministries", "0003_ministry_image_url"),
    ]

    operations = [
        migrations.AlterField(
            model_name="ministry",
            name="video_title",
            field=models.CharField(blank=True, help_text="Featured video title.", max_length=160),
        ),
        migrations.AlterField(
            model_name="ministry",
            name="video_url",
            field=models.URLField(
                blank=True,
                help_text="Featured video URL. Use TikTok, YouTube, Cloudinary, Google Drive public link, or any hosted video URL.",
            ),
        ),
        migrations.AddField(
            model_name="ministry",
            name="culture_video_thumbnail_url",
            field=models.URLField(blank=True, help_text="Behind-the-scenes video thumbnail image URL."),
        ),
        migrations.AddField(
            model_name="ministry",
            name="culture_video_title",
            field=models.CharField(blank=True, help_text="Behind-the-scenes video title.", max_length=160),
        ),
        migrations.AddField(
            model_name="ministry",
            name="culture_video_url",
            field=models.URLField(blank=True, help_text="Behind-the-scenes video URL."),
        ),
        migrations.AddField(
            model_name="ministry",
            name="growth_video_thumbnail_url",
            field=models.URLField(blank=True, help_text="Growth path / interest area video thumbnail image URL."),
        ),
        migrations.AddField(
            model_name="ministry",
            name="growth_video_title",
            field=models.CharField(blank=True, help_text="Growth path / interest area video title.", max_length=160),
        ),
        migrations.AddField(
            model_name="ministry",
            name="growth_video_url",
            field=models.URLField(blank=True, help_text="Growth path / interest area video URL."),
        ),
        migrations.AddField(
            model_name="ministry",
            name="video_thumbnail_url",
            field=models.URLField(blank=True, help_text="Featured video thumbnail image URL."),
        ),
    ]
