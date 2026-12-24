from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from core.models import MerchandiseOrder, SiteSetting
from events.models import EventRegistration
from members.models import JoinRequest
from ministries.models import MinistryInterest

from .models import EmailLog


APPROVAL_STATUSES = {"approved", "joined", "confirmed"}
SMTP_NOT_CONFIGURED = "smtp_not_configured"
NO_RECIPIENT = "no_recipient"
ALREADY_SENT = "already_sent"
NOT_APPROVED = "not_approved"
UNCHANGED_STATUS = "unchanged_status"
SENT = "sent"
SEND_FAILED = "send_failed"


def _clean_status(value):
    return (value or "").strip().lower()


def _recipient_email(obj):
    return getattr(obj, "email", "") or getattr(obj, "institutional_email", "")


def _person_name(obj):
    return getattr(obj, "full_name", "") or getattr(obj, "name", "") or "Campus Pulse family"


def approval_email_preview(obj):
    settings_obj = SiteSetting.load()
    ministry_name = settings_obj.ministry_name or "Campus Pulse"
    whatsapp_line = ""
    if settings_obj.whatsapp_group_url:
        whatsapp_line = (
            "\n\nJoin our WhatsApp group so you do not miss updates, reminders, and family communication:\n"
            f"{settings_obj.whatsapp_group_url}"
        )

    if isinstance(obj, EventRegistration):
        subject = f"You're approved for {obj.event.title}"
        body = (
            f"Hello {_person_name(obj)},\n\n"
            f"Welcome to {obj.event.title}. Your registration has been approved, and we are excited to have you with us.\n\n"
            f"Venue: {obj.event.venue}\nDate: {obj.event.date}\n\n"
            f"{whatsapp_line}\n\n"
            f"{ministry_name}"
        )
    elif isinstance(obj, MinistryInterest):
        subject = f"Welcome to {obj.ministry.name}"
        body = (
            f"Hello {_person_name(obj)},\n\n"
            f"Your request to join {obj.ministry.name} has been approved. Welcome to the team. "
            "A steward will guide you on the next step.\n\n"
            f"{whatsapp_line}\n\n"
            f"{ministry_name}"
        )
    elif isinstance(obj, MerchandiseOrder):
        item_name = obj.item.name if obj.item else "your Campus Pulse merch"
        item_category = obj.item.get_category_display() if obj.item else "Campus Pulse merch"
        image_lines = []
        if obj.item:
            if obj.item.front_src:
                image_lines.append(f"Front view: {obj.item.front_src}")
            if obj.item.back_src:
                image_lines.append(f"Back view: {obj.item.back_src}")
            elif obj.item.image_url and obj.item.image_url != obj.item.front_src:
                image_lines.append(f"Product image: {obj.item.image_url}")
        images_text = "\n".join(image_lines) if image_lines else "Product images will be shared by the store team."
        order_note = f"\nYour note: {obj.message}\n" if obj.message else ""
        subject = "Your Campus Pulse store order is confirmed"
        body = (
            f"Hello {_person_name(obj)},\n\n"
            "Your Campus Pulse store order has been confirmed. Thank you for booking ministry wear with us.\n\n"
            "Order details:\n"
            f"Product: {item_name}\n"
            f"Category: {item_category}\n"
            f"Color: {obj.get_color_display()}\n"
            f"Size: {obj.size or 'To be confirmed'}\n"
            f"Quantity: {obj.quantity}\n"
            f"{order_note}\n"
            "Product images:\n"
            f"{images_text}\n\n"
            "Processing and delivery:\n"
            "Your order will be processed within 2 to 3 working days. "
            "Collection or delivery will be confirmed within 5 to 7 working days, "
            "depending on stock, printing, and the store team's schedule.\n\n"
            "If anything needs to change, reply to this email and the store team will help you.\n\n"
            f"{whatsapp_line}\n\n"
            f"{ministry_name}"
        )
    else:
        subject = f"Welcome to {ministry_name}"
        body = (
            f"Hello {_person_name(obj)},\n\n"
            f"Your request has been approved. Welcome to the {ministry_name} family. "
            "We are excited to walk with you.\n\n"
            f"{whatsapp_line}\n\n"
            f"{ministry_name}"
        )

    return subject, body


def _smtp_is_configured():
    backend = getattr(settings, "EMAIL_BACKEND", "")
    if "smtp" not in backend:
        return True
    return bool(
        getattr(settings, "EMAIL_HOST", "")
        and getattr(settings, "EMAIL_HOST_USER", "")
        and getattr(settings, "EMAIL_HOST_PASSWORD", "")
    )


def email_delivery_ready():
    """Return whether approval emails can be sent by the website itself."""
    return _smtp_is_configured()


def _record_email_log(obj, recipient, subject, body, status, from_email="", sent_by=None, error_message=""):
    sent_at = timezone.now() if status == SENT else None
    EmailLog.objects.create(
        recipient=recipient,
        subject=subject,
        body=body,
        status=status,
        from_email=from_email,
        related_model=obj.__class__.__name__,
        related_object_id=getattr(obj, "pk", None),
        related_object_label=str(obj),
        error_message=error_message,
        sent_at=sent_at,
        sent_by=sent_by if getattr(sent_by, "is_authenticated", False) else None,
    )


def send_approval_confirmation(obj, previous_status=None, subject=None, body=None, force=False, sent_by=None):
    """Send one welcome email when a dashboard request becomes approved."""
    current_status = _clean_status(getattr(obj, "status", ""))
    if current_status not in APPROVAL_STATUSES:
        return NOT_APPROVED
    if not force and _clean_status(previous_status) == current_status:
        return UNCHANGED_STATUS
    if not force and getattr(obj, "confirmation_sent_at", None):
        return ALREADY_SENT

    recipient = _recipient_email(obj)
    if not recipient:
        return NO_RECIPIENT
    if not _smtp_is_configured():
        return SMTP_NOT_CONFIGURED

    if not subject or not body:
        subject, body = approval_email_preview(obj)
    site_email = SiteSetting.load().email
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "") or site_email or getattr(settings, "EMAIL_HOST_USER", None)
    try:
        sent_count = send_mail(subject, body, from_email, [recipient], fail_silently=False)
    except Exception as exc:
        _record_email_log(obj, recipient, subject, body, "failed", from_email, sent_by, str(exc))
        return SEND_FAILED

    if not sent_count:
        _record_email_log(obj, recipient, subject, body, "failed", from_email, sent_by, "Email backend returned 0.")
        return SEND_FAILED

    _record_email_log(obj, recipient, subject, body, SENT, from_email, sent_by)
    if hasattr(obj, "confirmation_sent_at"):
        obj.confirmation_sent_at = timezone.now()
        obj.save(update_fields=["confirmation_sent_at"])
    return SENT
