from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0008_gamescore"),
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
                ],
                default="verse_rush",
                max_length=40,
            ),
        ),
        migrations.AddField(
            model_name="gamescore",
            name="attempt_id",
            field=models.CharField(blank=True, max_length=80, null=True, unique=True),
        ),
        migrations.AddField(
            model_name="gamescore",
            name="duration_seconds",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="gamescore",
            name="ended_reason",
            field=models.CharField(
                choices=[
                    ("completed", "Completed"),
                    ("page_left", "Page left"),
                    ("time_up", "Time up"),
                    ("manual_submit", "Manual submit"),
                ],
                default="completed",
                max_length=30,
            ),
        ),
    ]
