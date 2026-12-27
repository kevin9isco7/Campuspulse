from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("members", "0004_memberlogincode_full_name"),
    ]

    operations = [
        migrations.AddField(
            model_name="joinrequest",
            name="birth_date",
            field=models.DateField(blank=True, help_text="Member's date of birth for private birthday tracking.", null=True),
        ),
        migrations.AddField(
            model_name="memberlogincode",
            name="birth_date",
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="joinrequest",
            name="last_birthday_email_year",
            field=models.PositiveIntegerField(blank=True, editable=False, null=True),
        ),
    ]
