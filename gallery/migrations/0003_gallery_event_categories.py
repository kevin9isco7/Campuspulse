from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("gallery", "0002_galleryitem_photo_url_alter_galleryitem_photo"),
    ]

    operations = [
        migrations.AlterField(
            model_name="galleryitem",
            name="category",
            field=models.CharField(
                choices=[
                    ("night_encounter", "Night Encounter"),
                    ("outreach", "Outreach"),
                    ("colour_fest", "Colorfest"),
                    ("handover", "Handover"),
                    ("mission_week", "Mission Week"),
                    ("bonfire", "Bonfire"),
                    ("ndejje_week", "Ndejje Week"),
                    ("dance_outreach", "Dance Outreach"),
                    ("sunday_services", "Sunday Services"),
                    ("fellowships", "Fellowships"),
                    ("leadership", "Leadership"),
                    ("alumni", "Alumni"),
                    ("other", "Other"),
                ],
                max_length=40,
            ),
        ),
    ]
