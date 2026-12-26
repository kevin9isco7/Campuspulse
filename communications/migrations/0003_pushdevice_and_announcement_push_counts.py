import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("communications", "0002_announcement"),
        ("members", "0004_memberlogincode_full_name"),
    ]

    operations = [
        migrations.AddField(
            model_name="announcement",
            name="push_sent_count",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="announcement",
            name="push_failed_count",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.CreateModel(
            name="PushDevice",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("token", models.CharField(max_length=2048, unique=True)),
                ("platform", models.CharField(choices=[("android", "Android app"), ("web", "Web app")], max_length=16)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("last_seen_at", models.DateTimeField(auto_now=True)),
                ("member", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="push_devices", to="members.joinrequest")),
            ],
            options={"ordering": ["-last_seen_at"]},
        ),
        migrations.AddIndex(
            model_name="pushdevice",
            index=models.Index(fields=["member", "platform"], name="comm_push_member_platform_idx"),
        ),
    ]
