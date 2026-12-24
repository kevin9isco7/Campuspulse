# Generated for Campus Pulse merchandise color choices.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0005_merchandiseitem_back_image_url_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="merchandiseorder",
            name="color",
            field=models.CharField(
                choices=[
                    ("black", "Black"),
                    ("white", "White"),
                    ("grey", "Grey"),
                    ("peach", "Peach"),
                ],
                default="black",
                max_length=20,
            ),
        ),
    ]
