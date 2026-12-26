from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0016_gamescore_add_board_games"),
    ]

    operations = [
        migrations.CreateModel(
            name="GameRoom",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("code", models.CharField(max_length=8, unique=True)),
                ("game", models.CharField(choices=[("snakes_ladders", "Snakes & Ladders"), ("ludo", "Ludo"), ("block_blast", "Block Blast")], max_length=40)),
                ("host_name", models.CharField(max_length=80)),
                ("guest_name", models.CharField(blank=True, max_length=80)),
                ("host_token_hash", models.CharField(max_length=64)),
                ("guest_token_hash", models.CharField(blank=True, max_length=64)),
                ("status", models.CharField(choices=[("waiting", "Waiting for player"), ("playing", "In progress"), ("finished", "Finished")], default="waiting", max_length=16)),
                ("state", models.JSONField(default=dict)),
                ("revision", models.PositiveIntegerField(default=0)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.AddIndex(
            model_name="gameroom",
            index=models.Index(fields=["status", "-created_at"], name="core_gamero_status_1d39e1_idx"),
        ),
    ]
