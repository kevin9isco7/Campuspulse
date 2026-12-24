# Generated for Campus Pulse merchandise front/back product images.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0004_merchandiseitem_merchandiseorder"),
    ]

    operations = [
        migrations.AddField(
            model_name="merchandiseitem",
            name="back_image_url",
            field=models.URLField(blank=True, help_text="Paste the hosted back-view product image URL."),
        ),
        migrations.AddField(
            model_name="merchandiseitem",
            name="front_image_url",
            field=models.URLField(blank=True, help_text="Paste the hosted front-view product image URL."),
        ),
    ]
