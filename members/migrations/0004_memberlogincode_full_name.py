from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("members", "0003_memberlogincode"),
    ]

    operations = [
        migrations.AddField(
            model_name="memberlogincode",
            name="full_name",
            field=models.CharField(blank=True, default="", max_length=120),
        ),
    ]
