from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("ministries", "0004_ministry_extra_video_fields"),
    ]

    operations = [
        migrations.AddField(
            model_name="ministry",
            name="show_video_section",
            field=models.BooleanField(
                default=True,
                help_text="Turn off to hide this ministry's video cards on the public site without deleting URLs.",
            ),
        ),
    ]
