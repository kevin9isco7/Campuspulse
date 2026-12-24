from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0014_birthdaycelebrant_leader_profile_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="pulseitem",
            name="image_url",
            field=models.URLField(blank=True, help_text="Upload an image or paste its hosted image URL."),
        ),
    ]

