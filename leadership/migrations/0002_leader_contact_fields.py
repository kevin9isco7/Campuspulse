from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("leadership", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="leader",
            name="phone",
            field=models.CharField(blank=True, max_length=40),
        ),
        migrations.AddField(
            model_name="leader",
            name="whatsapp",
            field=models.CharField(blank=True, max_length=40),
        ),
        migrations.AddField(
            model_name="leader",
            name="email",
            field=models.EmailField(blank=True, max_length=254),
        ),
    ]
