import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.utils import timezone

from .models import WhatsAppLog


WHATSAPP_NOT_CONFIGURED = "whatsapp_not_configured"
WHATSAPP_SENT = "sent"
WHATSAPP_FAILED = "failed"


def whatsapp_delivery_ready():
    """Return whether WhatsApp Cloud API credentials are available."""
    return bool(settings.WHATSAPP_PHONE_NUMBER_ID and settings.WHATSAPP_ACCESS_TOKEN)


def send_whatsapp_message(to_phone, body, related_obj=None, sent_by=None, recipient_name=""):
    """Send a reviewed WhatsApp message from the official Business number."""
    clean_phone = "".join(character for character in (to_phone or "") if character.isdigit())
    if clean_phone.startswith("0") and len(clean_phone) >= 10:
        clean_phone = f"256{clean_phone[1:]}"

    log_kwargs = {
        "recipient_phone": clean_phone or to_phone,
        "recipient_name": recipient_name,
        "body": body,
        "related_model": related_obj.__class__.__name__ if related_obj else "",
        "related_object_id": getattr(related_obj, "pk", None),
        "related_object_label": str(related_obj) if related_obj else "",
        "sent_by": sent_by if getattr(sent_by, "is_authenticated", False) else None,
    }

    if not clean_phone:
        WhatsAppLog.objects.create(status="failed", error_message="No recipient phone number.", **log_kwargs)
        return WHATSAPP_FAILED
    if not whatsapp_delivery_ready():
        WhatsAppLog.objects.create(
            status="failed",
            error_message="WhatsApp Business API settings are not configured in Vercel.",
            **log_kwargs,
        )
        return WHATSAPP_NOT_CONFIGURED

    url = (
        f"https://graph.facebook.com/{settings.WHATSAPP_API_VERSION}/"
        f"{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    )
    payload = {
        "messaging_product": "whatsapp",
        "to": clean_phone,
        "type": "text",
        "text": {
            "preview_url": False,
            "body": body,
        },
    }
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=20) as response:
            response_data = json.loads(response.read().decode("utf-8") or "{}")
    except HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        WhatsAppLog.objects.create(status="failed", error_message=error_body, **log_kwargs)
        return WHATSAPP_FAILED
    except (URLError, TimeoutError, ValueError) as exc:
        WhatsAppLog.objects.create(status="failed", error_message=str(exc), **log_kwargs)
        return WHATSAPP_FAILED

    message_id = ""
    messages = response_data.get("messages") or []
    if messages:
        message_id = messages[0].get("id", "")
    WhatsAppLog.objects.create(
        status="sent",
        provider_message_id=message_id,
        sent_at=timezone.now(),
        **log_kwargs,
    )
    return WHATSAPP_SENT
