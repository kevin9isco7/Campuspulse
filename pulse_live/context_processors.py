from django.db import DatabaseError
from django.utils import timezone

from .models import LiveMeeting


def pulse_live_status(request):
    """Expose a lightweight live flag for the global navigation."""
    try:
        now = timezone.now()
        is_live = LiveMeeting.objects.filter(
            status="live",
            start_datetime__lte=now,
            end_datetime__gte=now,
        ).exists()
    except DatabaseError:
        is_live = False
    return {"pulse_live_is_live": is_live}
