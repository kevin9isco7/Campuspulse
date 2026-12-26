from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0015_pulseitem_image_url"),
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
                    ("snakes_ladders", "Snakes & Ladders"),
                    ("ludo", "Ludo"),
                    ("block_blast", "Block Blast"),
                ],
                default="verse_rush",
                max_length=40,
            ),
        ),
    ]
