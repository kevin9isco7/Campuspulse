from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from dashboard.models import EmailLog
from dashboard.notifications import SENT, email_delivery_ready
from dashboard.whatsapp import WHATSAPP_SENT, send_whatsapp_message


def birthday_gift_message(gift):
    """Build the message sent to the birthday celebrant after a visitor submits a gift."""
    lines = [
        f"Happy birthday {gift.celebrant.full_name}!",
        "Campus Pulse celebrates you today.",
        f"Gift / message type: {gift.get_gift_type_display()}",
    ]
    if gift.message:
        lines.append(f"Message: {gift.message}")
    lines.append(f"From: {gift.giver_name}")
    if gift.giver_phone:
        lines.append(f"Contact: {gift.giver_phone}")
    if gift.giver_email:
        lines.append(f"Email: {gift.giver_email}")
    return "\n\n".join(lines)


def forward_birthday_gift(gift):
    """Forward a visitor birthday gift/message to the celebrant and keep dashboard logs."""
    celebrant = gift.celebrant
    body = birthday_gift_message(gift)
    result = {"email": "skipped", "whatsapp": "skipped"}

    if celebrant.email:
        subject = f"Birthday message from {gift.giver_name}"
        from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "") or getattr(settings, "EMAIL_HOST_USER", "")
        if email_delivery_ready():
            try:
                sent_count = send_mail(subject, body, from_email, [celebrant.email], fail_silently=False)
            except Exception as exc:
                EmailLog.objects.create(
                    recipient=celebrant.email,
                    subject=subject,
                    body=body,
                    status="failed",
                    from_email=from_email,
                    related_model=gift.__class__.__name__,
                    related_object_id=gift.pk,
                    related_object_label=str(gift),
                    error_message=str(exc),
                )
                result["email"] = "failed"
            else:
                if sent_count:
                    EmailLog.objects.create(
                        recipient=celebrant.email,
                        subject=subject,
                        body=body,
                        status=SENT,
                        from_email=from_email,
                        related_model=gift.__class__.__name__,
                        related_object_id=gift.pk,
                        related_object_label=str(gift),
                        sent_at=timezone.now(),
                    )
                    result["email"] = "sent"
                else:
                    EmailLog.objects.create(
                        recipient=celebrant.email,
                        subject=subject,
                        body=body,
                        status="failed",
                        from_email=from_email,
                        related_model=gift.__class__.__name__,
                        related_object_id=gift.pk,
                        related_object_label=str(gift),
                        error_message="Email backend returned 0.",
                    )
                    result["email"] = "failed"
        else:
            EmailLog.objects.create(
                recipient=celebrant.email,
                subject=subject,
                body=body,
                status="failed",
                from_email=from_email,
                related_model=gift.__class__.__name__,
                related_object_id=gift.pk,
                related_object_label=str(gift),
                error_message="SMTP email settings are not configured in Vercel production.",
            )
            result["email"] = "failed"

    if celebrant.whatsapp_digits:
        whatsapp_result = send_whatsapp_message(
            celebrant.whatsapp_digits,
            body,
            related_obj=gift,
            recipient_name=celebrant.full_name,
        )
        result["whatsapp"] = "sent" if whatsapp_result == WHATSAPP_SENT else "failed"

    if result["email"] == "sent" or result["whatsapp"] == "sent":
        gift.status = "contacted"
        gift.save(update_fields=["status", "updated_at"])
    return result
