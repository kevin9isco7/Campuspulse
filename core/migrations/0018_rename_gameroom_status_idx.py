from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0017_gameroom"),
    ]

    operations = [
        migrations.RenameIndex(
            model_name="gameroom",
            old_name="core_gamero_status_1d39e1_idx",
            new_name="core_gamero_status_feb28a_idx",
        ),
    ]
