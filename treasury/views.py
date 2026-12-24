from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Q, Sum
from django.forms import modelform_factory
from django.http import Http404
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods

from core.models import MerchandiseOrder
from events.models import Event

from .models import StoreLedger, TreasuryBudget, TreasuryTransaction


CONFIRMED_MONEY_STATUSES = ["confirmed", "reconciled"]


TREASURY_SECTIONS = {
    "budgets": {
        "title": "Budgets",
        "model": TreasuryBudget,
        "list_fields": ["title", "category", "planned_amount", "approved_amount", "currency", "status"],
    },
    "transactions": {
        "title": "Giving & Expenses",
        "model": TreasuryTransaction,
        "list_fields": ["transaction_type", "source", "title", "amount", "currency", "transaction_date", "status"],
    },
    "store-ledger": {
        "title": "Store Ledger",
        "model": StoreLedger,
        "list_fields": ["batch_name", "item", "quantity_ordered", "quantity_sold", "amount_received", "status"],
    },
    "store-bookings": {
        "title": "Store Bookings",
        "model": MerchandiseOrder,
        "list_fields": ["item", "full_name", "phone", "color", "size", "quantity", "internal_total_amount", "payment_state", "status"],
    },
}


def treasury_has_access(user):
    return user.is_authenticated and (
        user.is_superuser or user.is_staff or user.groups.filter(name="Treasury").exists()
    )


def section_config(slug):
    try:
        return TREASURY_SECTIONS[slug]
    except KeyError as exc:
        raise Http404("Treasury section not found.") from exc


def treasury_context(active="overview"):
    return {
        "treasury_sections": [{"slug": slug, **config} for slug, config in TREASURY_SECTIONS.items()],
        "active_section": active,
    }


def display_value(obj, field_name):
    display_method = getattr(obj, f"get_{field_name}_display", None)
    value = display_method() if callable(display_method) else getattr(obj, field_name)
    if value is True:
        return "Yes"
    if value is False:
        return "No"
    if value is None or value == "":
        return "-"
    return value


def object_approval(obj):
    """Return treasury approval actions without exposing full records to main admin."""
    approval_map = {
        TreasuryBudget: {"status": "approved", "label": "Approve budget"},
        TreasuryTransaction: {"status": "confirmed", "label": "Confirm money"},
        StoreLedger: {"status": "selling", "label": "Approve batch"},
    }
    config = approval_map.get(type(obj))
    if not config or not hasattr(obj, "status"):
        return {"can_approve": False}
    current_status = (obj.status or "").strip().lower()
    target_status = config["status"]
    return {
        "can_approve": current_status != target_status and current_status not in {"closed", "reconciled"},
        "label": config["label"],
        "status": target_status,
    }


def style_form(form):
    for field in form.fields.values():
        widget = field.widget
        input_type = getattr(widget, "input_type", "")
        css_class = "form-check-input" if input_type == "checkbox" else "form-control"
        widget.attrs["class"] = f"{widget.attrs.get('class', '')} {css_class}".strip()
    return form


def treasury_form(config):
    exclude = ["recorded_by"] if config["model"] is TreasuryTransaction else None
    return modelform_factory(config["model"], fields="__all__", exclude=exclude)


def money_total(queryset):
    return queryset.aggregate(total=Sum("amount"))["total"] or 0


def budget_total(queryset, field="approved_amount"):
    return queryset.aggregate(total=Sum(field))["total"] or 0


def store_total(queryset, field):
    return queryset.aggregate(total=Sum(field))["total"] or 0


def merch_orders_total(queryset):
    return sum(order.internal_total_amount for order in queryset.select_related("item"))


def merch_order_rows(limit=8):
    rows = []
    orders = MerchandiseOrder.objects.select_related("item").exclude(status="cancelled").order_by("-created_at")[:limit]
    for order in orders:
        is_paid = order.status in {"confirmed", "fulfilled"}
        rows.append(
            {
                "order": order,
                "amount": order.internal_total_amount,
                "state": order.payment_state,
                "css_class": "paid" if is_paid else "pending",
            }
        )
    return rows


def source_totals(source):
    confirmed = TreasuryTransaction.objects.filter(source=source, status__in=CONFIRMED_MONEY_STATUSES)
    collected = money_total(confirmed.filter(transaction_type="income"))
    spent = money_total(confirmed.filter(transaction_type="expense"))
    return {
        "collected": collected,
        "spent": spent,
        "balance": collected - spent,
    }


def budget_breakdown(category):
    budgets = TreasuryBudget.objects.filter(category=category).exclude(status="draft")
    planned = budget_total(budgets, "planned_amount")
    approved = budget_total(budgets.filter(status__in=["approved", "closed"]))
    return {
        "planned": planned,
        "approved": approved,
        "remaining": approved,
    }


def event_money_rows():
    events = Event.objects.filter(
        Q(treasurybudget__isnull=False) | Q(treasurytransaction__isnull=False)
    ).distinct()
    rows = []
    for event in events:
        budgets = TreasuryBudget.objects.filter(event=event).exclude(status="draft")
        approved = budget_total(budgets.filter(status__in=["approved", "closed"]))
        confirmed = TreasuryTransaction.objects.filter(event=event, status__in=CONFIRMED_MONEY_STATUSES)
        collected = money_total(confirmed.filter(transaction_type="income"))
        spent = money_total(confirmed.filter(transaction_type="expense"))
        rows.append(
            {
                "title": event.title,
                "budget": approved,
                "collected": collected,
                "spent": spent,
                "balance": collected - spent,
            }
        )
    return rows


def meeting_day_rows():
    transactions = TreasuryTransaction.objects.filter(source="meeting", status__in=CONFIRMED_MONEY_STATUSES).order_by(
        "-transaction_date"
    )
    grouped = {}
    for item in transactions:
        day = grouped.setdefault(
            item.transaction_date,
            {"date": item.transaction_date, "collected": 0, "spent": 0, "balance": 0, "note": ""},
        )
        if item.transaction_type == "income":
            day["collected"] += item.amount
        else:
            day["spent"] += item.amount
    for day in grouped.values():
        day["balance"] = day["collected"] - day["spent"]
        day["note"] = "No money collected that day" if day["collected"] == 0 else "Collection recorded"
    return list(grouped.values())[:8]


class TreasuryLoginView(LoginView):
    template_name = "treasury/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy("treasury:overview")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["username"].widget.attrs.update({"placeholder": "treasurer@campuspulse.org"})
        form.fields["password"].widget.attrs.update({"placeholder": "Enter treasury password"})
        return form


class TreasuryLogoutView(LogoutView):
    next_page = reverse_lazy("treasury:login")


@login_required(login_url="treasury:login")
def overview(request):
    if not treasury_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    confirmed_transactions = TreasuryTransaction.objects.filter(status__in=CONFIRMED_MONEY_STATUSES)
    income = money_total(confirmed_transactions.filter(transaction_type="income"))
    expenses = money_total(confirmed_transactions.filter(transaction_type="expense"))
    pending_income = money_total(TreasuryTransaction.objects.filter(transaction_type="income", status="pending"))
    pending_expenses = money_total(TreasuryTransaction.objects.filter(transaction_type="expense", status="pending"))
    budgeted = budget_total(TreasuryBudget.objects.filter(status__in=["approved", "closed"]))
    planned_budget = budget_total(TreasuryBudget.objects.exclude(status="draft"), "planned_amount")
    store_batches = StoreLedger.objects.filter(status__in=["selling", "closed"])
    store_batch_received = store_total(store_batches, "amount_received")
    store_batch_expected = sum(batch.expected_revenue for batch in store_batches)
    store_cost = sum(batch.production_cost for batch in store_batches)
    store_orders_qs = MerchandiseOrder.objects.select_related("item").exclude(status="cancelled")
    pending_store_orders = store_orders_qs.filter(status__in=["new", "contacted"])
    confirmed_store_orders = store_orders_qs.filter(status__in=["confirmed", "fulfilled"])
    store_pending = merch_orders_total(pending_store_orders)
    store_received = merch_orders_total(confirmed_store_orders) + store_batch_received
    store_expected = merch_orders_total(store_orders_qs) + store_batch_expected
    store_balance = store_received - store_cost
    store_orders = store_orders_qs.count()
    giving_totals = source_totals("giving")
    category_cards = [
        {"label": "Events", **source_totals("event"), **budget_breakdown("event")},
        {"label": "Meetings & practices", **source_totals("meeting"), **budget_breakdown("meeting")},
        {"label": "Giving", **giving_totals, "planned": 0, "approved": 0, "remaining": giving_totals["balance"]},
        {
            "label": "Store / merch",
            "collected": store_received,
            "spent": store_cost,
            "balance": store_balance,
            "planned": store_expected,
            "approved": store_cost,
            "remaining": store_balance,
        },
        {"label": "Ministry departments", **source_totals("ministry"), **budget_breakdown("ministry")},
    ]

    return render(
        request,
        "treasury/overview.html",
        {
            **treasury_context("overview"),
            "income": income,
            "expenses": expenses,
            "balance": income - expenses,
            "budgeted": budgeted,
            "planned_budget": planned_budget,
            "pending_income": pending_income,
            "pending_expenses": pending_expenses,
            "store_received": store_received,
            "store_expected": store_expected,
            "store_cost": store_cost,
            "store_balance": store_balance,
            "store_pending": store_pending,
            "store_orders": store_orders,
            "confirmed_store_orders": confirmed_store_orders.count(),
            "store_order_rows": merch_order_rows(),
            "category_cards": category_cards,
            "event_rows": event_money_rows(),
            "meeting_rows": meeting_day_rows(),
            "recent_transactions": TreasuryTransaction.objects.all()[:6],
            "active_budgets": TreasuryBudget.objects.exclude(status="closed")[:6],
        },
    )


@login_required(login_url="treasury:login")
def section_list(request, section):
    if not treasury_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    objects = config["model"].objects.all()
    fields = config["list_fields"]
    rows = [
        {
            "object": obj,
            "values": [display_value(obj, field) for field in fields],
            "approval": object_approval(obj),
        }
        for obj in objects
    ]
    return render(
        request,
        "treasury/section_list.html",
        {**treasury_context(section), "section": {"slug": section, **config}, "fields": fields, "rows": rows},
    )


@login_required(login_url="treasury:login")
@require_http_methods(["POST"])
def section_approve(request, section, pk):
    if not treasury_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    obj = get_object_or_404(config["model"], pk=pk)
    approval = object_approval(obj)
    if not approval.get("can_approve"):
        messages.info(request, "This treasury record is already approved or cannot be approved from here.")
        return redirect("treasury:section_list", section=section)

    obj.status = approval["status"]
    obj.save(update_fields=["status"])
    messages.success(request, f"{obj} approved for main admin summary.")
    return redirect("treasury:section_list", section=section)


@login_required(login_url="treasury:login")
@require_http_methods(["GET", "POST"])
def section_create(request, section):
    if not treasury_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    Form = treasury_form(config)
    form = style_form(Form(request.POST or None))
    if form.is_valid():
        obj = form.save(commit=False)
        if hasattr(obj, "recorded_by") and not obj.recorded_by_id:
            obj.recorded_by = request.user
        obj.save()
        form.save_m2m()
        return redirect("treasury:section_list", section=section)
    return render(
        request,
        "treasury/section_form.html",
        {**treasury_context(section), "section": {"slug": section, **config}, "form": form, "mode": "Create"},
    )


@login_required(login_url="treasury:login")
@require_http_methods(["GET", "POST"])
def section_edit(request, section, pk):
    if not treasury_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    obj = get_object_or_404(config["model"], pk=pk)
    Form = treasury_form(config)
    form = style_form(Form(request.POST or None, instance=obj))
    if form.is_valid():
        edited = form.save(commit=False)
        if hasattr(edited, "recorded_by") and not edited.recorded_by_id:
            edited.recorded_by = request.user
        edited.save()
        form.save_m2m()
        return redirect("treasury:section_list", section=section)
    return render(
        request,
        "treasury/section_form.html",
        {**treasury_context(section), "section": {"slug": section, **config}, "form": form, "object": obj, "mode": "Edit"},
    )


@login_required(login_url="treasury:login")
@require_http_methods(["GET", "POST"])
def section_delete(request, section, pk):
    if not treasury_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    obj = get_object_or_404(config["model"], pk=pk)
    if request.method == "POST":
        obj.delete()
        return redirect("treasury:section_list", section=section)
    return render(
        request,
        "treasury/confirm_delete.html",
        {**treasury_context(section), "section": {"slug": section, **config}, "object": obj},
    )
