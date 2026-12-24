from django.conf import settings
from django.db import models

from core.models import MerchandiseItem, MerchandiseOrder, TimeStampedModel
from events.models import Event
from ministries.models import Ministry


class TreasuryBudget(TimeStampedModel):
    CATEGORY_CHOICES = [
        ("event", "Event"),
        ("meeting", "Meeting"),
        ("store", "Store / Merch"),
        ("ministry", "Ministry Department"),
        ("outreach", "Outreach"),
        ("general", "General"),
    ]
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("submitted", "Submitted"),
        ("approved", "Approved"),
        ("closed", "Closed"),
    ]

    title = models.CharField(max_length=160)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="general")
    event = models.ForeignKey(Event, on_delete=models.SET_NULL, null=True, blank=True)
    ministry = models.ForeignKey(Ministry, on_delete=models.SET_NULL, null=True, blank=True)
    planned_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    approved_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=12, default="UGX")
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="draft")
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class TreasuryTransaction(TimeStampedModel):
    TYPE_CHOICES = [
        ("income", "Income"),
        ("expense", "Expense"),
    ]
    SOURCE_CHOICES = [
        ("giving", "Giving"),
        ("store", "Store / Merch"),
        ("event", "Event"),
        ("meeting", "Meeting"),
        ("ministry", "Ministry Department"),
        ("other", "Other"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("reconciled", "Reconciled"),
    ]

    transaction_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    source = models.CharField(max_length=30, choices=SOURCE_CHOICES, default="other")
    title = models.CharField(max_length=160)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=12, default="UGX")
    transaction_date = models.DateField()
    budget = models.ForeignKey(TreasuryBudget, on_delete=models.SET_NULL, null=True, blank=True, related_name="transactions")
    event = models.ForeignKey(Event, on_delete=models.SET_NULL, null=True, blank=True)
    store_order = models.ForeignKey(MerchandiseOrder, on_delete=models.SET_NULL, null=True, blank=True)
    received_from_or_paid_to = models.CharField(max_length=160, blank=True)
    payment_method = models.CharField(max_length=80, blank=True)
    receipt_url = models.URLField(blank=True, help_text="Paste a hosted receipt/proof image or document URL.")
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="pending")
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ["-transaction_date", "-created_at"]

    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.title}"


class StoreLedger(TimeStampedModel):
    STATUS_CHOICES = [
        ("planned", "Planned"),
        ("ordered", "Ordered"),
        ("selling", "Selling"),
        ("closed", "Closed"),
    ]

    item = models.ForeignKey(MerchandiseItem, on_delete=models.SET_NULL, null=True, blank=True)
    batch_name = models.CharField(max_length=160)
    quantity_ordered = models.PositiveIntegerField(default=0)
    quantity_sold = models.PositiveIntegerField(default=0)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    selling_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    amount_received = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=12, default="UGX")
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="planned")
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.batch_name

    @property
    def expected_revenue(self):
        return self.quantity_ordered * self.selling_price

    @property
    def production_cost(self):
        return self.quantity_ordered * self.unit_cost
