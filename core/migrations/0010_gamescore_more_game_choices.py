from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0009_gamescore_attempt_id_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="gamescore",
            name="game",
            field=models.CharField(
                choices=[
                    ("verse_rush", "Verse Rush"),
                    ("memory_chain", "Memory Chain"),
                    ("scripture_cipher", "Scripture Cipher"),
                    ("mission_logic", "Mission Logic"),
                    ("pulse_grid", "Pulse Grid"),
                    ("word_lock", "Word Lock"),
                ],
                default="verse_rush",
                max_length=40,
            ),
        ),
    ]
