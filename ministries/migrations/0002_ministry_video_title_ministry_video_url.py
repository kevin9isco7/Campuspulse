from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("ministries", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="ministry",
            name="video_title",
            field=models.CharField(blank=True, max_length=160),
        ),
        migrations.AddField(
            model_name="ministry",
            name="video_url",
            field=models.URLField(blank=True),
        ),
    ]
