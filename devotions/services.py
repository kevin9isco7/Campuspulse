import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.apps import apps
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import EmailMessage, get_connection
from django.core.validators import validate_email
from django.utils import timezone
from django.utils.text import slugify

from core.models import SiteSetting
from communications.push import send_push_to_all_members
from dashboard.models import EmailLog
from .models import Devotional


def publish_due_devotions():
    """Publish scheduled devotions whose publication time has passed."""
    now = timezone.now()
    due_devotions = list(
        Devotional.objects.filter(status="scheduled", scheduled_for__lte=now).only("id", "scheduled_for")
    )
    for devotional in due_devotions:
        devotional.status = "published"
        devotional.publication_date = timezone.localtime(devotional.scheduled_for).date()
        devotional.save(update_fields=["status", "publication_date", "updated_at"])
        send_push_to_all_members(
            f"Morning devotion: {devotional.title}",
            devotional.scripture_reference,
            devotional.get_absolute_url(),
        )
    return {"published": len(due_devotions), "devotion_ids": [devotional.pk for devotional in due_devotions]}
def _response_text(response_data):
    parts = []
    for item in response_data.get("output", []):
        if item.get("type") != "message":
            continue
        for content in item.get("content", []):
            if content.get("type") == "output_text":
                parts.append(content.get("text", ""))
    return "\n".join(part for part in parts if part).strip()


def generate_daily_devotion(today=None, scheduled_for=None):
    """Create one theme-led devotion, optionally scheduled for a future publication time."""
    today = today or timezone.localdate()
    existing = Devotional.objects.filter(
        status__in=("published", "scheduled"), publication_date=today
    ).first()
    if existing:
        return {"created": False, "reason": "already_exists", "devotion_id": existing.pk}
    if not settings.OPENAI_API_KEY:
        return {"created": False, "reason": "openai_not_configured"}

    site = SiteSetting.load()
    theme = (site.semester_theme or "Kingdom Alignment").strip()
    recent = list(
        Devotional.objects.filter(status="published")
        .order_by("-publication_date")
        .values_list("title", "scripture_reference")[:14]
    )
    recent_text = "\n".join(f"- {title} ({reference})" for title, reference in recent) or "None yet."
    prompt = f"""Create the Campus Pulse morning devotion for {today.isoformat()}.
Semester theme: {theme}
Recent title and scripture references to avoid repeating:
{recent_text}

Return only one valid JSON object with string fields: title, scripture_reference, scripture_text, content.
Write for university students in a Christian Union community. Keep it biblically grounded, warm, practical, and aligned with the semester theme. Do not claim that God gave you a private revelation. Use a clear, specific title. Pick a Scripture reference that has not appeared in the recent list. In scripture_text, provide a short accurate quotation from the King James Version (1-3 verses) and identify it by scripture_reference. In content, write about 250-350 words with short labeled sections: Reflection, Put it into practice, and Prayer. Avoid markdown, HTML, invented quotations, and repeating yesterday's wording."""
    request_body = json.dumps({
        "model": settings.OPENAI_MODEL,
        "input": prompt,
        "max_output_tokens": 1400,
        "store": False,
    }).encode("utf-8")
    request = Request(
        "https://api.openai.com/v1/responses",
        data=request_body,
        headers={
            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=60) as response:
            response_data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        error_code = ""
        try:
            error_data = json.loads(exc.read().decode("utf-8"))
            error_info = error_data.get("error", {})
            if isinstance(error_info, dict):
                error_code = str(error_info.get("code") or error_info.get("type") or "")
        except (AttributeError, UnicodeDecodeError, json.JSONDecodeError):
            pass
        detail = f" ({error_code})" if error_code else ""
        raise RuntimeError(f"OpenAI returned HTTP {exc.code}{detail} while creating the devotion.") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise RuntimeError("OpenAI could not be reached while creating today's devotion.") from exc

    raw_text = _response_text(response_data)
    if raw_text.startswith("```"):
        raw_text = raw_text.removeprefix("```").removesuffix("```").strip()
        if raw_text.startswith("json"):
            raw_text = raw_text[4:].strip()
    try:
        generated = json.loads(raw_text)
    except (TypeError, json.JSONDecodeError) as exc:
        raise RuntimeError("OpenAI returned an invalid devotion format.") from exc
    fields = ("title", "scripture_reference", "scripture_text", "content")
    if not isinstance(generated, dict) or any(not str(generated.get(key, "")).strip() for key in fields):
        raise RuntimeError("OpenAI returned an incomplete devotion.")

    title = str(generated["title"]).strip()[:180]
    base_slug = f"morning-devotion-{today.isoformat()}-{slugify(title)[:70]}".strip("-")
    slug = base_slug
    suffix = 2
    while Devotional.objects.filter(slug=slug).exists():
        slug = f"{base_slug}-{suffix}"
        suffix += 1
    devotional = Devotional.objects.create(
        title=title,
        slug=slug,
        scripture_reference=str(generated["scripture_reference"]).strip()[:120],
        scripture_text=str(generated["scripture_text"]).strip(),
        content=str(generated["content"]).strip(),
        author="Campus Pulse Devotional Team",
        publication_date=today,
        scheduled_for=scheduled_for,
        category=theme[:80],
        status="scheduled" if scheduled_for else "published",
        featured=True,
    )
    if not scheduled_for:
        send_push_to_all_members(
            f"Morning devotion: {devotional.title}",
            devotional.scripture_reference,
            devotional.get_absolute_url(),
        )
    return {
        "created": True,
        "devotion_id": devotional.pk,
        "title": devotional.title,
        "status": devotional.status,
        "scheduled_for": devotional.scheduled_for.isoformat() if devotional.scheduled_for else None,
    }


def saved_email_addresses():
    """Collect and deduplicate addresses stored on application records."""
    addresses = set()
    for model in apps.get_models():
        for field in model._meta.get_fields():
            if not getattr(field, "concrete", False) or field.get_internal_type() != "EmailField":
                continue
            values = model.objects.exclude(**{f"{field.name}__isnull": True}).exclude(
                **{f"{field.name}__exact": ""}
            ).values_list(field.name, flat=True).iterator()
            for value in values:
                address = str(value or "").strip().lower()
                if address:
                    try:
                        validate_email(address)
                    except ValidationError:
                        continue
                    addresses.add(address)
    return sorted(addresses)


def send_daily_devotion_emails(devotional, public_url):
    """Send the devotion once to each unique saved address, privately by BCC."""
    addresses = saved_email_addresses()
    subject = f"Morning Devotion: {devotional.title}"
    body = (
        f"Campus Pulse Morning Devotion\n{devotional.publication_date:%A, %B %d, %Y}\n\n"
        f"{devotional.title}\n{devotional.scripture_reference}\n\n"
        f"{devotional.scripture_text}\n\n{devotional.content}\n\n"
        f"Read and share the devotion: {public_url}\n\n"
        "With love,\nCampus Pulse"
    )
    from_email = settings.DEFAULT_FROM_EMAIL
    result = {"recipients": len(addresses), "sent": 0, "failed": 0, "skipped": 0}
    if "smtp" in settings.EMAIL_BACKEND.lower() and not (
        settings.EMAIL_HOST and settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD
    ):
        return {**result, "error": "SMTP email settings are not configured."}

    already_sent = {
        str(address).lower() for address in
        EmailLog.objects.filter(
            related_model="Devotional",
            related_object_id=devotional.pk,
            subject=subject,
            status="sent",
        ).values_list("recipient", flat=True)
    }
    pending = [address for address in addresses if address not in already_sent]
    result["skipped"] = len(addresses) - len(pending)
    if not pending:
        return result

    connection = get_connection()
    from_email = from_email or settings.EMAIL_HOST_USER
    for offset in range(0, len(pending), 40):
        batch = pending[offset:offset + 40]
        try:
            message = EmailMessage(
                subject=subject,
                body=body,
                from_email=from_email,
                to=[],
                bcc=batch,
                connection=connection,
            )
            if not message.send(fail_silently=False):
                raise RuntimeError("Email backend returned 0.")
        except Exception as exc:
            for address in batch:
                EmailLog.objects.create(
                    recipient=address,
                    subject=subject,
                    body=body,
                    status="failed",
                    from_email=from_email,
                    related_model="Devotional",
                    related_object_id=devotional.pk,
                    related_object_label=devotional.title,
                    error_message=str(exc),
                )
            result["failed"] += len(batch)
            continue

        for address in batch:
            EmailLog.objects.create(
                recipient=address,
                subject=subject,
                body=body,
                status="sent",
                from_email=from_email,
                related_model="Devotional",
                related_object_id=devotional.pk,
                related_object_label=devotional.title,
                sent_at=timezone.now(),
            )
        result["sent"] += len(batch)
    return result
