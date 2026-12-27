from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from dashboard.models import EmailLog
from members.models import JoinRequest

from .models import BirthdayCelebrant, SiteSetting


def birthday_email_preview(celebrant):
    """Build the automatic birthday email for one registered celebrant."""
    site_settings = SiteSetting.load()
    ministry_name = site_settings.ministry_name or "Campus Pulse"
    first_name = celebrant.full_name.split()[0] if celebrant.full_name else "friend"
    whatsapp_line = ""
    if site_settings.whatsapp_group_url:
        whatsapp_line = (
            "\n\nCelebrate with the Campus Pulse family and stay close to updates here:\n"
            f"{site_settings.whatsapp_group_url}"
        )

    celebration_note = getattr(celebrant, "celebration_note", "")
    personal_note = (
        f"\n\nA note from the family:\n{celebration_note}"
        if celebration_note
        else ""
    )
    subject = f"Happy Birthday, {first_name}! Campus Pulse celebrates you"
    body = (
        f"Hello {celebrant.full_name},\n\n"
        f"Happy birthday from the {ministry_name} family.\n\n"
        "Today we thank God for your life, your story, and the grace He has placed on you. "
        "May this new year be filled with deeper faith, wisdom, joy, and open doors. "
        "May God's favor and peace follow you in every step you take."
        f"{personal_note}\n\n"
        "Our prayer for you:\n"
        "May the Lord bless you, keep you, strengthen you, and cause His purpose in you to shine brightly.\n\n"
        f"With love,\n{ministry_name}"
        f"{whatsapp_line}"
    )
    return subject, body


def birthday_email_delivery_ready():
    """Return whether SMTP email delivery is configured for automatic birthday mail."""
    backend = getattr(settings, "EMAIL_BACKEND", "")
    if "smtp" not in backend:
        return True
    return bool(
        getattr(settings, "EMAIL_HOST", "")
        and getattr(settings, "EMAIL_HOST_USER", "")
        and getattr(settings, "EMAIL_HOST_PASSWORD", "")
    )


def log_birthday_email(celebrant, subject, body, status, from_email, error_message=""):
    sent_at = timezone.now() if status == "sent" else None
    EmailLog.objects.create(
        recipient=celebrant.email,
        subject=subject,
        body=body,
        status=status,
        from_email=from_email,
        related_model=celebrant.__class__.__name__,
        related_object_id=celebrant.pk,
        related_object_label=str(celebrant),
        error_message=error_message,
        sent_at=sent_at,
    )


def send_birthday_email(celebrant, today=None, force=False):
    """Send one celebrant's birthday email and record the result in Sent Emails."""
    today = today or timezone.localdate()
    result = {
        "status": "skipped",
        "error": "",
        "recipient": celebrant.email,
    }
    if not celebrant.email:
        result["error"] = "No email address is saved for this celebrant."
        return result
    if not force and celebrant.last_birthday_email_year == today.year:
        result["status"] = "already_sent"
        return result
    if not birthday_email_delivery_ready():
        result["error"] = "SMTP email settings are not configured."
        return result

    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "") or getattr(settings, "EMAIL_HOST_USER", "")
    subject, body = birthday_email_preview(celebrant)
    try:
        sent_count = send_mail(subject, body, from_email, [celebrant.email], fail_silently=False)
    except Exception as exc:
        result["status"] = "failed"
        result["error"] = str(exc)
        log_birthday_email(celebrant, subject, body, "failed", from_email, str(exc))
        return result

    if not sent_count:
        result["status"] = "failed"
        result["error"] = "Email backend returned 0."
        log_birthday_email(celebrant, subject, body, "failed", from_email, result["error"])
        return result

    celebrant.last_birthday_email_year = today.year
    celebrant.save(update_fields=["last_birthday_email_year", "updated_at"])
    log_birthday_email(celebrant, subject, body, "sent", from_email)
    result["status"] = "sent"
    return result


def send_birthday_emails_for_today(today=None):
    """Send birthday emails for today's active registered birthdays once per year."""
    today = today or timezone.localdate()
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "") or getattr(settings, "EMAIL_HOST_USER", "")
    result = {
        "date": today.isoformat(),
        "ready": birthday_email_delivery_ready(),
        "sent": 0,
        "failed": 0,
        "skipped": 0,
        "recipients": [],
        "errors": [],
    }
    if not result["ready"]:
        result["errors"].append("SMTP email settings are not configured.")
        return result

    celebrants = (
        BirthdayCelebrant.objects.filter(
            is_active=True,
            birth_date__month=today.month,
            birth_date__day=today.day,
        )
        .exclude(email="")
        .exclude(last_birthday_email_year=today.year)
    )
    member_emails = set(celebrants.values_list("email", flat=True))
    members = JoinRequest.objects.filter(
        status__in=("new", "contacted", "approved", "joined"),
        birth_date__month=today.month,
        birth_date__day=today.day,
    ).exclude(email="").exclude(last_birthday_email_year=today.year).exclude(email__in=member_emails)

    for celebrant in list(celebrants) + list(members):
        send_result = send_birthday_email(celebrant, today=today)
        if send_result["status"] == "sent":
            result["sent"] += 1
            result["recipients"].append(celebrant.email)
        elif send_result["status"] == "failed":
            result["failed"] += 1
            result["errors"].append(f"{celebrant.email}: {send_result['error']}")

    result["skipped"] = BirthdayCelebrant.objects.filter(
        is_active=True,
        birth_date__month=today.month,
        birth_date__day=today.day,
    ).filter(last_birthday_email_year=today.year).count()
    result["skipped"] += JoinRequest.objects.filter(
        status__in=("new", "contacted", "approved", "joined"),
        birth_date__month=today.month,
        birth_date__day=today.day,
        last_birthday_email_year=today.year,
    ).count()
    return result
