from dataclasses import asdict, is_dataclass
from datetime import timedelta
import json

from django.contrib import messages
from django.http import JsonResponse
from django.db import DatabaseError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .models import (
    LiveChatMessage,
    LiveMeeting,
    LiveMeetingReminder,
    LiveParticipantPresence,
    LivePrayerPoint,
    LiveRaisedHand,
    LiveScripture,
    LiveSignal,
    MeetingAttendance,
)
from .services.live_provider import LiveProviderError, get_live_provider


RESTRICTED_VISIBILITIES = {"executive", "leaders", "department"}
RESTRICTED_MEETING_TYPES = {"executive", "leadership", "department"}


def user_is_live_leader(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


def permitted_meeting_queryset(user, queryset):
    """Hide leader-only rooms from people who should not even see them."""
    if user_is_live_leader(user):
        return queryset
    queryset = queryset.exclude(visibility__in=RESTRICTED_VISIBILITIES).exclude(meeting_type__in=RESTRICTED_MEETING_TYPES)
    return queryset


def user_can_join_meeting(user, meeting):
    """Server-side join rule for Pulse Live rooms."""
    if meeting.visibility in RESTRICTED_VISIBILITIES or meeting.meeting_type in RESTRICTED_MEETING_TYPES:
        return user_is_live_leader(user)
    if meeting.requires_authentication:
        return user.is_authenticated
    return True


def user_can_host_meeting(user, meeting):
    if not user_is_live_leader(user):
        return False
    if user.is_superuser or user.is_staff:
        return True
    return meeting.host_id == user.id or meeting.co_hosts.filter(pk=user.pk).exists()


def participant_display_name(user, fallback="Guest"):
    if user.is_authenticated:
        full_name = user.get_full_name()
        email = getattr(user, "email", "") or user.get_username()
        if full_name and email:
            return f"{full_name} ({email})"
        return full_name or email or user.get_username()
    return fallback


def guest_session_key(meeting):
    return f"pulse_live_guest_{meeting.pk}"


def guest_identity(request, meeting):
    data = request.session.get(guest_session_key(meeting), {})
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    if not name or not email:
        return None
    role = str(data.get("role", "participant")).strip()
    return {
        "name": name[:120],
        "email": email[:254],
        "role": role if role in {"host", "participant", "guest"} else "participant",
        "host_session": bool(data.get("host_session")),
    }


def default_join_identity(user):
    if not user.is_authenticated:
        return {"name": "", "email": ""}
    return {
        "name": user.get_full_name() or user.get_username(),
        "email": getattr(user, "email", "") or user.get_username(),
    }


def live_now_queryset():
    now = timezone.now()
    return LiveMeeting.objects.filter(status="live", start_datetime__lte=now, end_datetime__gte=now)


def upcoming_queryset():
    now = timezone.now()
    return LiveMeeting.objects.filter(status__in=["scheduled", "waiting"], end_datetime__gte=now).order_by("start_datetime")


def permitted_history_queryset(user):
    queryset = LiveMeeting.objects.filter(status="ended").order_by("-start_datetime")
    return permitted_meeting_queryset(user, queryset)


@require_http_methods(["GET", "POST"])
def landing(request):
    """Pulse Live landing page with live/next gathering state."""
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"{reverse('dashboard:login')}?next={request.path}")
        meeting = get_object_or_404(LiveMeeting, pk=request.POST.get("meeting_id"))
        LiveMeetingReminder.objects.get_or_create(meeting=meeting, user=request.user)
        messages.success(request, f"Reminder saved for {meeting.title}.")
        return redirect("pulse_live:landing")

    try:
        live_meeting = permitted_meeting_queryset(request.user, live_now_queryset()).first()
        next_meeting = permitted_meeting_queryset(request.user, upcoming_queryset()).first()
        recent_meetings = permitted_history_queryset(request.user)[:3]
    except DatabaseError:
        live_meeting = None
        next_meeting = None
        recent_meetings = []
        messages.warning(request, "Pulse Live is being prepared. Please run migrations if this is a fresh deployment.")

    return render(
        request,
        "pulse_live/landing.html",
        {
            "live_meeting": live_meeting,
            "next_meeting": next_meeting,
            "recent_meetings": recent_meetings,
        },
    )


def history(request):
    try:
        meetings = permitted_history_queryset(request.user)[:30]
    except DatabaseError:
        meetings = []
        messages.warning(request, "Pulse Live history is being prepared.")
    return render(request, "pulse_live/history.html", {"meetings": meetings})


def room(request, slug):
    meeting = get_object_or_404(LiveMeeting, slug=slug)
    if meeting.requires_authentication and not request.user.is_authenticated:
        return redirect(f"{reverse('dashboard:login')}?next={request.path}")
    if not user_can_join_meeting(request.user, meeting):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('dashboard:login')}?next={request.path}")
        return render(request, "errors/403.html", status=403)

    can_host = user_can_host_meeting(request.user, meeting)
    guest = guest_identity(request, meeting)

    if request.GET.get("host") == "1" and can_host:
        request.session[guest_session_key(meeting)] = {
            "name": request.user.get_full_name() or request.user.get_username(),
            "email": getattr(request.user, "email", "") or request.user.get_username(),
            "role": "host",
            "host_session": True,
        }
        request.session.modified = True
        return redirect("pulse_live:room", slug=meeting.slug)

    user_identity_values = {
        value.lower()
        for value in [
            getattr(request.user, "email", "") if request.user.is_authenticated else "",
            request.user.get_username() if request.user.is_authenticated else "",
        ]
        if value
    }
    valid_host_identity = bool(guest and can_host and guest["role"] == "host" and guest["host_session"])
    stale_shared_admin_identity = bool(guest and can_host and not valid_host_identity and guest["email"].lower() in user_identity_values)
    if guest and ((guest["role"] == "host" and not valid_host_identity) or stale_shared_admin_identity):
        request.session.pop(guest_session_key(meeting), None)
        request.session.modified = True
        guest = None

    if request.method == "POST" and request.POST.get("action") == "reset_live_identity":
        request.session.pop(guest_session_key(meeting), None)
        request.session.modified = True
        return redirect("pulse_live:room", slug=meeting.slug)

    if request.method == "POST" and request.POST.get("action") == "guest_join":
        guest_name = request.POST.get("guest_name", "").strip()
        guest_email = request.POST.get("guest_email", "").strip().lower()
        if guest_name and guest_email and "@" in guest_email:
            join_role = "participant" if request.user.is_authenticated else "guest"
            request.session[guest_session_key(meeting)] = {"name": guest_name[:120], "email": guest_email[:254], "role": join_role}
            request.session.modified = True
            return redirect("pulse_live:room", slug=meeting.slug)
        messages.error(request, "Please enter your name and a valid email before joining Pulse Live.")
        guest = None

    if not guest:
        default_identity = {"name": "", "email": ""} if can_host else default_join_identity(request.user)
        return render(
            request,
            "pulse_live/room.html",
            {
                "meeting": meeting,
                "media_access": None,
                "media_access_payload": {},
                "presence_url": reverse("pulse_live:presence", kwargs={"slug": meeting.slug}),
                "signal_url": reverse("pulse_live:signal", kwargs={"slug": meeting.slug}),
                "provider_error": "",
                "prayer_points": meeting.prayer_points.filter(active=True)[:8],
                "scriptures": meeting.scriptures.all()[:5],
                "chat_messages": meeting.chat_messages.filter(deleted_by_moderator=False)[:20],
                "attendance": meeting.attendance_records.all()[:24],
                "raised_hands": meeting.raised_hands.filter(status="raised")[:12],
                "is_host": False,
                "can_host": can_host,
                "guest_join_required": True,
                "default_join_name": default_identity["name"],
                "default_join_email": default_identity["email"],
            },
        )

    is_host = can_host and guest["role"] == "host" and guest["host_session"]
    participant_name = f"{guest['name']} ({guest['email']})"

    if meeting.record_attendance:
        MeetingAttendance.objects.filter(meeting=meeting, guest_email=guest["email"], left_at__isnull=True).first() or MeetingAttendance.objects.create(
            meeting=meeting,
            user=request.user if request.user.is_authenticated else None,
            guest_name=guest["name"],
            guest_email=guest["email"],
            joined_at=timezone.now(),
            attendance_status="present",
            role_in_meeting="host" if is_host else ("participant" if request.user.is_authenticated else "guest"),
        )

    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "chat" and meeting.allow_chat:
            body = request.POST.get("message", "").strip()
            if body:
                LiveChatMessage.objects.create(
                    meeting=meeting,
                    sender=request.user if request.user.is_authenticated else None,
                    guest_name=guest["name"],
                    message=body[:1000],
                )
        elif action == "raise_hand" and meeting.allow_raise_hand:
            LiveRaisedHand.objects.create(
                meeting=meeting,
                user=request.user if request.user.is_authenticated else None,
                guest_name=guest["name"],
                status="raised",
            )
            messages.success(request, "Your hand is raised. The host can see it.")
        elif action == "prayer_point" and is_host and meeting.enable_prayer_panel:
            title = request.POST.get("title", "").strip()
            content = request.POST.get("content", "").strip()
            if title and content:
                LivePrayerPoint.objects.create(
                    meeting=meeting,
                    title=title[:120],
                    content=content,
                    order=meeting.prayer_points.count() + 1,
                    created_by=request.user,
                    highlighted=True,
                )
        elif action == "scripture" and is_host and meeting.enable_scripture_panel:
            reference = request.POST.get("reference", "").strip()
            text = request.POST.get("text", "").strip()
            note = request.POST.get("note", "").strip()
            if reference and text:
                LiveScripture.objects.create(
                    meeting=meeting,
                    reference=reference[:120],
                    text=text,
                    note=note,
                    posted_by=request.user,
                    highlighted=True,
                )
        elif action == "end_meeting" and is_host:
            meeting.status = "ended"
            meeting.end_datetime = timezone.now()
            meeting.save(update_fields=["status", "end_datetime", "visibility", "requires_authentication", "updated_at"])
            messages.success(request, f"{meeting.title} has ended.")
            return redirect("pulse_live:landing")
        return redirect("pulse_live:room", slug=meeting.slug)

    try:
        media_access = get_live_provider().generate_access_token(meeting, participant_name, role="host" if is_host else "participant")
        provider_error = ""
    except LiveProviderError as exc:
        media_access = None
        provider_error = str(exc)

    return render(
        request,
        "pulse_live/room.html",
        {
            "meeting": meeting,
            "media_access": media_access,
            "media_access_payload": asdict(media_access) if media_access and is_dataclass(media_access) else {},
            "presence_url": reverse("pulse_live:presence", kwargs={"slug": meeting.slug}),
            "signal_url": reverse("pulse_live:signal", kwargs={"slug": meeting.slug}),
            "provider_error": provider_error,
            "prayer_points": meeting.prayer_points.filter(active=True)[:8],
            "scriptures": meeting.scriptures.all()[:5],
            "chat_messages": meeting.chat_messages.filter(deleted_by_moderator=False)[:20],
            "attendance": meeting.attendance_records.all()[:24],
            "raised_hands": meeting.raised_hands.filter(status="raised")[:12],
            "is_host": is_host,
            "can_host": can_host,
            "guest_join_required": False,
        },
    )


@require_http_methods(["POST"])
def presence(request, slug):
    meeting = get_object_or_404(LiveMeeting, slug=slug)
    if not user_can_join_meeting(request.user, meeting):
        return JsonResponse({"error": "Not allowed"}, status=403)

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        payload = {}

    client_id = str(payload.get("client_id", "")).strip()[:120]
    if not client_id:
        return JsonResponse({"error": "Missing client_id"}, status=400)

    identity = guest_identity(request, meeting)
    is_host = user_can_host_meeting(request.user, meeting) and identity and identity["role"] == "host" and identity["host_session"]
    display_name = str(payload.get("display_name", "")).strip()[:120]
    if not display_name and identity:
        display_name = f"{identity['name']} ({identity['email']})"
    if not display_name:
        display_name = participant_display_name(request.user, "Guest")
    LiveParticipantPresence.objects.update_or_create(
        meeting=meeting,
        client_id=client_id,
        defaults={
            "user": request.user if request.user.is_authenticated else None,
            "display_name": display_name,
            "role": "host" if is_host else "participant",
            "last_seen": timezone.now(),
        },
    )
    active_since = timezone.now() - timedelta(seconds=35)
    participants = [
        {
            "client_id": item.client_id,
            "name": item.display_name or "Participant",
            "role": item.role,
        }
        for item in LiveParticipantPresence.objects.filter(meeting=meeting, last_seen__gte=active_since).exclude(client_id=client_id).order_by("created_at")[:12]
    ]
    return JsonResponse({"participants": participants})


@require_http_methods(["GET", "POST"])
def signal(request, slug):
    meeting = get_object_or_404(LiveMeeting, slug=slug)
    if not user_can_join_meeting(request.user, meeting):
        return JsonResponse({"error": "Not allowed"}, status=403)

    if request.method == "POST":
        try:
            payload = json.loads(request.body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        sender_client_id = str(payload.get("client_id", "")).strip()[:120]
        target_client_id = str(payload.get("target_client_id", "")).strip()[:120]
        signal_type = str(payload.get("signal_type", "")).strip()[:40]
        signal_payload = payload.get("payload", {})
        if not sender_client_id or not target_client_id or signal_type not in {"offer", "answer", "candidate"}:
            return JsonResponse({"error": "Invalid signal"}, status=400)

        identity = guest_identity(request, meeting)
        sender_name = f"{identity['name']} ({identity['email']})" if identity else participant_display_name(request.user)
        LiveSignal.objects.create(
            meeting=meeting,
            sender_client_id=sender_client_id,
            sender_name=sender_name,
            target_client_id=target_client_id,
            signal_type=signal_type,
            payload=signal_payload if isinstance(signal_payload, dict) else {},
        )
        return JsonResponse({"ok": True})

    client_id = request.GET.get("client_id", "").strip()[:120]
    after = request.GET.get("after", "0")
    try:
        after_id = int(after)
    except (TypeError, ValueError):
        after_id = 0
    if not client_id:
        return JsonResponse({"signals": []})

    fresh_since = timezone.now() - timedelta(minutes=5)
    signals = LiveSignal.objects.filter(
        meeting=meeting,
        target_client_id=client_id,
        id__gt=after_id,
        created_at__gte=fresh_since,
    ).order_by("id")[:80]
    return JsonResponse(
        {
            "signals": [
                {
                    "id": item.id,
                    "sender_client_id": item.sender_client_id,
                    "sender_name": item.sender_name,
                    "signal_type": item.signal_type,
                    "payload": item.payload,
                }
                for item in signals
            ]
        }
    )
