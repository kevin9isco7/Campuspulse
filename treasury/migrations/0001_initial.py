from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("core", "0006_merchandiseorder_color"),
        ("events", "0004_event_video_thumbnails"),
        ("ministries", "0005_ministry_show_video_section"),
    ]

    operations = [
        migrations.CreateModel(
            name="TreasuryBudget",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("title", models.CharField(max_length=160)),
                ("category", models.CharField(choices=[("event", "Event"), ("meeting", "Meeting"), ("store", "Store / Merch"), ("ministry", "Ministry Department"), ("outreach", "Outreach"), ("general", "General")], default="general", max_length=30)),
                ("planned_amount", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("approved_amount", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("currency", models.CharField(default="UGX", max_length=12)),
                ("start_date", models.DateField(blank=True, null=True)),
                ("end_date", models.DateField(blank=True, null=True)),
                ("status", models.CharField(choices=[("draft", "Draft"), ("submitted", "Submitted"), ("approved", "Approved"), ("closed", "Closed")], default="draft", max_length=30)),
                ("notes", models.TextField(blank=True)),
                ("event", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="events.event")),
                ("ministry", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="ministries.ministry")),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="StoreLedger",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("batch_name", models.CharField(max_length=160)),
                ("quantity_ordered", models.PositiveIntegerField(default=0)),
                ("quantity_sold", models.PositiveIntegerField(default=0)),
                ("unit_cost", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("selling_price", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("amount_received", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("currency", models.CharField(default="UGX", max_length=12)),
                ("status", models.CharField(choices=[("planned", "Planned"), ("ordered", "Ordered"), ("selling", "Selling"), ("closed", "Closed")], default="planned", max_length=30)),
                ("notes", models.TextField(blank=True)),
                ("item", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="core.merchandiseitem")),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="TreasuryTransaction",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("transaction_type", models.CharField(choices=[("income", "Income"), ("expense", "Expense")], max_length=20)),
                ("source", models.CharField(choices=[("giving", "Giving"), ("store", "Store / Merch"), ("event", "Event"), ("meeting", "Meeting"), ("ministry", "Ministry Department"), ("other", "Other")], default="other", max_length=30)),
                ("title", models.CharField(max_length=160)),
                ("amount", models.DecimalField(decimal_places=2, max_digits=12)),
                ("currency", models.CharField(default="UGX", max_length=12)),
                ("transaction_date", models.DateField()),
                ("received_from_or_paid_to", models.CharField(blank=True, max_length=160)),
                ("payment_method", models.CharField(blank=True, max_length=80)),
                ("receipt_url", models.URLField(blank=True, help_text="Paste a hosted receipt/proof image or document URL.")),
                ("status", models.CharField(choices=[("pending", "Pending"), ("confirmed", "Confirmed"), ("reconciled", "Reconciled")], default="pending", max_length=30)),
                ("notes", models.TextField(blank=True)),
                ("budget", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="transactions", to="treasury.treasurybudget")),
                ("event", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="events.event")),
                ("recorded_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
                ("store_order", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="core.merchandiseorder")),
            ],
            options={"ordering": ["-transaction_date", "-created_at"]},
        ),
    ]
