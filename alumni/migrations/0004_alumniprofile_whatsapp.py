from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("alumni", "0003_alumni_profile_hub_fields"),
    ]

    operations = [
        migrations.AddField(
            model_name="alumniprofile",
            name="whatsapp",
            field=models.CharField(
                blank=True,
                help_text="Use international format, for example +256700000000.",
                max_length=40,
            ),
        ),
    ]
