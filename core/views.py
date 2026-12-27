from django.conf import settings as django_settings
from datetime import datetime, time, timedelta
from datetime import date as date_type
import logging
import json
import secrets

from django.db import DatabaseError, transaction
from django.db.models import F, Q
from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.core.mail import send_mail
from django.http import FileResponse, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import ensure_csrf_cookie
from django.templatetags.static import static
from django.utils import timezone
from django.utils.text import slugify

from alumni.forms import AlumniNetworkForm
from alumni.models import AlumniProfile
from communications.models import Announcement, PushDevice
from devotions.forms import DevotionalCommentForm
from devotions.models import Devotional, DevotionalComment, DevotionalReaction
from devotions.services import generate_daily_devotion, publish_due_devotions, send_daily_devotion_emails
from events.models import Event
from gallery.models import GalleryItem
from leadership.models import Leader
from members.models import JoinRequest
from ministries.models import Ministry
from testimonies.models import Testimony

from .birthday_delivery import forward_birthday_gift
from .forms import BirthdayGiftForm, ContactMessageForm, JoinRequestForm, MerchandiseOrderForm
from .birthday_emails import send_birthday_emails_for_today
from .models import BirthdayCelebrant, ContentBlock, GameRoom, GameScore, MerchandiseItem, PulseItem, SiteSetting
from .game_rooms import ROOM_GAMES, apply_room_action, make_room_code, new_room_state, player_side, room_payload, token_hash
from members.models import MemberLoginCode

logger = logging.getLogger(__name__)


def pwa_service_worker(request):
    response = FileResponse(
        open(django_settings.BASE_DIR / "static" / "js" / "service-worker.js", "rb"),
        content_type="application/javascript; charset=utf-8",
    )
    response["Service-Worker-Allowed"] = "/"
    response["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response


# Fallback profiles used before real Leader records are added in the dashboard.
# When dashboard Leader records exist, steward_profiles() maps those records
# into this same dictionary shape so templates do not need separate branches.
DEFAULT_STEWARDS = [
    {
        "slug": "david-o",
        "name": "David O.",
        "full_name": "David Oluwaseun",
        "role": "Visionary Lead",
        "photo_url": static("img/stitch/about-campus-pulse-4.png"),
        "bio": "David helps carry the vision of Campus Pulse, guiding students toward bold faith, service, and kingdom impact on campus.",
        "responsibilities": ["Vision casting", "Leadership oversight", "Campus strategy", "Student discipleship"],
    },
    {
        "slug": "sarah-m",
        "name": "Sarah M.",
        "full_name": "Sarah M.",
        "role": "Campus Pastor",
        "photo_url": static("img/stitch/about-campus-pulse-5.png"),
        "bio": "Sarah shepherds students with care, prayer, and practical support so no one walks the campus journey alone.",
        "responsibilities": ["Pastoral care", "Prayer support", "Student follow-up", "New member care"],
    },
    {
        "slug": "elijah-k",
        "name": "Elijah K.",
        "full_name": "Elijah K.",
        "role": "Worship Director",
        "photo_url": static("img/stitch/about-campus-pulse-6.png"),
        "bio": "Elijah leads the worship expression of the movement, helping students encounter God through music, excellence, and surrender.",
        "responsibilities": ["Worship team leadership", "Rehearsals", "Service flow", "Creative direction"],
    },
    {
        "slug": "joy-n",
        "name": "Joy N.",
        "full_name": "Joy N.",
        "role": "Creative Director",
        "photo_url": static("img/stitch/about-campus-pulse-7.png"),
        "bio": "Joy shapes the creative voice of Campus Pulse through storytelling, media, design, and moments that help the movement be seen clearly.",
        "responsibilities": ["Media direction", "Visual storytelling", "Content planning", "Creative team care"],
    },
]

# The About page steward strip is intentionally curated by person, not by role.
# Keep this order in sync with the public-facing ministry hierarchy requested by the team.
ABOUT_STEWARD_NAME_ORDER = [
    ("kevin",),
    ("gift",),
    ("branch",),
    ("hellen",),
    ("alvin",),
    ("mutazi", "mutabazi"),
]

PULSE_BLOG_POSTS = [
    {
        "slug": "welcome-september",
        "category": "Blog Update",
        "title": "Welcome to September",
        "excerpt": "A new month for connection, growth, worship, and family.",
        "image": static("img/posters/welcome-september-2026.jpeg"),
        "author": "Campus Pulse Team",
        "read_time": "4 min read",
        "body": (
            "September is more than another page on the calendar for Campus Pulse. It is a fresh invitation to gather, grow, serve, and carry the presence of God into ordinary campus life.\n\n"
            "This month, we are leaning into connection: welcoming new students, strengthening friendships, making room for ministry teams to serve with joy, and helping every student find a place in the family.\n\n"
            "As the semester moves, stay close to the Pulse. Watch for fellowship updates, ministry moments, devotionals, dance class, prayer gatherings, and opportunities to serve. You are not just invited to attend; you are invited to belong."
        ),
        "memory_intro": "A few simple memories from the month we are stepping into together.",
        "memory_photos": [
            {"image": static("img/posters/welcome-september-2026.jpeg"), "caption": "Welcome to September"},
            {"image": static("img/posters/freshers-picnic-2026.jpg"), "caption": "Freshers picnic invitation"},
            {"image": static("img/posters/dance-class-2026.jpeg"), "caption": "Dance class opening"},
        ],
        "memory_videos": [
            {"title": "September welcome recap", "url": "", "thumbnail": static("img/posters/welcome-september-2026.jpeg")},
            {"title": "Family moments", "url": "", "thumbnail": static("img/stitch/campus-pulse-home-2.png")},
        ],
    },
    {
        "slug": "mission-week-story",
        "category": "Mission Story",
        "title": "Mission Week: Why We Go",
        "excerpt": "What Mission Week means, what God did, and how students are learning to serve beyond the room.",
        "image": static("img/stitch/events-campus-pulse-3.png"),
        "author": "Campus Pulse Outreach",
        "read_time": "5 min read",
        "body": (
            "Mission Week is one of the ways Campus Pulse remembers that ministry does not end when the service closes. We pray, serve, speak, listen, and step into the real spaces where students need hope.\n\n"
            "During Mission Week, the family moves together through outreach, prayer walks, gospel conversations, practical service, and moments of encouragement. It trains students to carry compassion with courage and truth with love.\n\n"
            "Every semester, Mission Week gives us a rhythm of obedience. We look back at what God has done, prepare for what is ahead, and welcome every willing student to participate in the work of reaching people with Christ."
        ),
        "memory_intro": "These memories help the story feel real, not just announced.",
        "memory_photos": [
            {"image": static("img/stitch/events-campus-pulse-3.png"), "caption": "Campus outreach"},
            {"image": static("img/stitch/events-campus-pulse-4.png"), "caption": "Prayer and fellowship"},
            {"image": static("img/stitch/events-campus-pulse-5.png"), "caption": "Serving together"},
        ],
        "memory_videos": [
            {"title": "Mission Week highlights", "url": "", "thumbnail": static("img/stitch/events-campus-pulse-3.png")},
            {"title": "Prayer walk moments", "url": "", "thumbnail": static("img/stitch/events-campus-pulse-4.png")},
        ],
    },
    {
        "slug": "ministry-stories",
        "category": "Ministry Stories",
        "title": "Life Inside the Departments",
        "excerpt": "Stories from dance, worship, hospitality, prayer, media, outreach, and leadership teams.",
        "image": static("img/stitch/ministries-campus-pulse-3.png"),
        "author": "Campus Pulse Ministries",
        "read_time": "6 min read",
        "body": (
            "Campus Pulse is one family with many serving hands. Every department carries a different expression of the same heartbeat: worship, discipleship, welcome, prayer, creativity, care, and leadership.\n\n"
            "Dance helps students express worship through movement. Worship leads the room into surrender. Hospitality makes people feel seen. Media preserves the story. Outreach takes the family beyond itself. Leadership keeps the vision steady.\n\n"
            "These ministry stories help students understand where they can serve, grow, and belong. Your gift has a place here, and your service can become part of someone else's testimony."
        ),
        "memory_intro": "A look at the people, teams, and quiet work behind the ministry.",
        "memory_photos": [
            {"image": static("img/stitch/ministries-campus-pulse-1.png"), "caption": "Serving through movement"},
            {"image": static("img/stitch/ministries-campus-pulse-2.png"), "caption": "Prayer before ministry"},
            {"image": static("img/stitch/ministries-campus-pulse-3.png"), "caption": "Media and storytelling"},
        ],
        "memory_videos": [
            {"title": "Ministry team moments", "url": "", "thumbnail": static("img/stitch/ministries-campus-pulse-1.png")},
            {"title": "Behind the service", "url": "", "thumbnail": static("img/stitch/ministries-campus-pulse-2.png")},
        ],
    },
]


def is_direct_video_url(url):
    return (url or "").lower().split("?", 1)[0].endswith((".mp4", ".webm", ".ogg", ".mov", ".m4v"))


def pulse_blog_posts():
    posts = []
    for post in PULSE_BLOG_POSTS:
        key = f"pulse.blog.{post['slug']}"
        body = ContentBlock.value_for(f"{key}.body", post["body"])
        memory_photos = []
        for index, photo in enumerate(post.get("memory_photos", []), start=1):
            image = ContentBlock.value_for(f"{key}.memory_photo_{index}.image", photo["image"])
            caption = ContentBlock.value_for(f"{key}.memory_photo_{index}.caption", photo["caption"])
            if image:
                memory_photos.append({"image": image, "caption": caption})
        memory_videos = []
        for index, video in enumerate(post.get("memory_videos", []), start=1):
            url = ContentBlock.value_for(f"{key}.memory_video_{index}.url", video["url"])
            title = ContentBlock.value_for(f"{key}.memory_video_{index}.title", video["title"])
            thumbnail = ContentBlock.value_for(f"{key}.memory_video_{index}.thumbnail", video["thumbnail"])
            if url:
                memory_videos.append(
                    {
                        "url": url,
                        "title": title,
                        "thumbnail": thumbnail,
                        "is_direct": is_direct_video_url(url),
                    }
                )
        posts.append(
            {
                **post,
                "category": ContentBlock.value_for(f"{key}.category", post["category"]),
                "title": ContentBlock.value_for(f"{key}.title", post["title"]),
                "excerpt": ContentBlock.value_for(f"{key}.excerpt", post["excerpt"]),
                "image": ContentBlock.value_for(f"{key}.image", post["image"]),
                "author": ContentBlock.value_for(f"{key}.author", post["author"]),
                "read_time": ContentBlock.value_for(f"{key}.read_time", post["read_time"]),
                "body": body,
                "paragraphs": [paragraph.strip() for paragraph in body.split("\n\n") if paragraph.strip()],
                "memory_intro": ContentBlock.value_for(f"{key}.memory_intro", post["memory_intro"]),
                "memory_photos": memory_photos,
                "memory_videos": memory_videos,
            }
        )
    return posts


def profile_from_leader(leader, fallback_image="img/stitch/about-campus-pulse-4.png"):
    """Map a Leader record into the public profile shape used by templates."""
    return {
        "slug": slugify(leader.name),
        "name": leader.name,
        "full_name": leader.name,
        "role": leader.get_role_display(),
        "photo_url": leader.photo_src or static(fallback_image),
        "bio": leader.biography
        or f"{leader.name} serves Campus Pulse as {leader.get_role_display()}, helping students connect, grow, and serve.",
        "responsibilities": [
            item.strip()
            for item in (leader.responsibilities or "Student care\nMinistry leadership\nCampus follow-up").splitlines()
            if item.strip()
        ],
        "phone": leader.phone,
        "whatsapp": leader.whatsapp,
        "whatsapp_digits": "".join(character for character in leader.whatsapp if character.isdigit()),
        "email": leader.email,
        "academic_year": leader.academic_year,
    }


def about_steward_profiles():
    """Return the six curated people shown on the About page steward strip."""
    leaders = list(Leader.objects.filter(current=True).order_by("display_order", "name"))
    selected = []
    used_ids = set()
    for aliases in ABOUT_STEWARD_NAME_ORDER:
        leader = next(
            (
                item
                for item in leaders
                if item.pk not in used_ids and any(alias in item.name.lower() for alias in aliases)
            ),
            None,
        )
        if leader:
            selected.append(profile_from_leader(leader))
            used_ids.add(leader.pk)
    return selected or DEFAULT_STEWARDS


def steward_profiles():
    """Return dashboard leaders when available, otherwise Stitch-style fallback profiles."""
    leaders = list(Leader.objects.filter(current=True)[:8])
    if leaders:
        return [profile_from_leader(leader) for leader in leaders]
    return DEFAULT_STEWARDS


def leader_profiles(limit=None):
    """Return every current dashboard leader in the same shape used by public templates."""
    queryset = Leader.objects.filter(current=True)
    if limit:
        queryset = queryset[:limit]
    leaders = list(queryset)
    if not leaders:
        return DEFAULT_STEWARDS[:limit] if limit else DEFAULT_STEWARDS
    # Keep public contact links resilient even if dashboard numbers include spaces, +, or dashes.
    return [profile_from_leader(leader, "img/stitch/leadership-campus-pulse-1.png") for leader in leaders]


def home(request):
    """Homepage with editable Pulse items, ministries, events, and featured content."""
    settings = SiteSetting.load()
    today = timezone.localdate()
    birthday_filter = {
        "is_active": True,
        "birth_date__month": today.month,
        "birth_date__day": today.day,
    }
    posted_form = request.POST.get("form_name") if request.method == "POST" else ""
    merch_form = MerchandiseOrderForm(request.POST if posted_form == "merch_order" else None)
    birthday_form = BirthdayGiftForm(request.POST if posted_form == "birthday_gift" else None)
    birthday_form.fields["celebrant"].queryset = BirthdayCelebrant.objects.filter(**birthday_filter)
    if request.method == "POST" and request.POST.get("form_name") == "merch_order" and merch_form.is_valid():
        merch_form.save()
        messages.success(request, "Your merch booking has been received. The Campus Pulse team will contact you soon.")
        return redirect("core:home")
    if request.method == "POST" and request.POST.get("form_name") == "birthday_gift":
        try:
            if birthday_form.is_valid():
                gift = birthday_form.save()
                forward_birthday_gift(gift)
                messages.success(request, "Your birthday celebration has been sent and saved for Campus Pulse follow-up.")
                return redirect("core:home")
        except DatabaseError:
            birthday_form = None
            messages.error(request, "Birthday celebrations are being prepared. Please try again shortly.")

    dance_ministry = Ministry.objects.filter(is_active=True, name__icontains="dance").first()
    events = list(
        Event.objects.filter(
            status__in=["upcoming", "registration_open"],
            date__gte=timezone.localdate(),
            event_type__in=["bonfire", "festival", "fellowship", "worship", "service", "outreach"],
        )
        .order_by("date")[:3]
    )
    pulse_items = list(PulseItem.objects.filter(is_active=True).exclude(label="UP NEXT")[:3])
    if events:
        next_event = next((event for event in events if event.featured_event), None) or events[0]
        pulse_items.append(PulseItem(label="UP NEXT", title=next_event.title, detail=next_event.short_description))
    merch_items = MerchandiseItem.objects.filter(is_active=True)[:6]
    try:
        birthday_celebrants = list(BirthdayCelebrant.objects.filter(**birthday_filter)[:6])
        if not birthday_celebrants:
            birthday_form = None
    except DatabaseError:
        birthday_celebrants = []
        birthday_form = None
    featured_event = next((event for event in events if event.featured_event), None) or (events[0] if events else None)
    featured_devotional = Devotional.objects.filter(status="published", featured=True).first()
    featured_testimony = Testimony.objects.filter(approved=True, featured=True).first()
    return render(
        request,
        "core/home.html",
        {
            "settings": settings,
            "pulse_items": pulse_items,
            "dance_ministry": dance_ministry,
            "events": events,
            "featured_event": featured_event,
            "featured_devotional": featured_devotional,
            "featured_testimony": featured_testimony,
            "merch_items": merch_items,
            "merch_form": merch_form,
            "birthday_celebrants": birthday_celebrants,
            "birthday_form": birthday_form,
            "blog_posts": pulse_blog_posts(),
        },
    )


@require_GET
def birthday_email_cron(request):
    """Publish today's devotion, schedule tomorrow's, and send their emails."""
    expected_secret = getattr(django_settings, "CRON_SECRET", "")
    auth_header = request.headers.get("Authorization", "")
    is_authorized = bool(expected_secret and auth_header == f"Bearer {expected_secret}")
    if not django_settings.DEBUG and not is_authorized:
        return JsonResponse({"ok": False, "error": "Unauthorized birthday email cron request."}, status=401)

    birthday_result = send_birthday_emails_for_today()
    devotion_result = publish_due_devotions()
    devotion_email_results = []
    for devotion_id in devotion_result.get("devotion_ids", []):
        devotional = Devotional.objects.filter(pk=devotion_id).first()
        if devotional:
            devotion_email_results.append(send_daily_devotion_emails(
                devotional,
                request.build_absolute_uri(devotional.get_absolute_url()),
            ))

    today = timezone.localdate()
    try:
        published_today = Devotional.objects.filter(status="published", publication_date=today).first()
        if published_today:
            today_devotion = {
                "created": False,
                "reason": "already_published",
                "devotion_id": published_today.pk,
                "title": published_today.title,
            }
        else:
            today_devotion = generate_daily_devotion(today=today)
        today_devotional = Devotional.objects.filter(pk=today_devotion.get("devotion_id")).first()
        if today_devotional and today_devotional.status == "published":
            devotion_email_results.append(send_daily_devotion_emails(
                today_devotional,
                request.build_absolute_uri(today_devotional.get_absolute_url()),
            ))
    except RuntimeError as exc:
        today_devotion = {"created": False, "reason": str(exc)}
        logger.exception("Could not create today's Campus Pulse devotion")

    tomorrow = today + timedelta(days=1)
    scheduled_for = timezone.make_aware(
        datetime.combine(tomorrow, time(hour=7)),
        timezone.get_current_timezone(),
    )
    try:
        next_day_devotion = generate_daily_devotion(today=tomorrow, scheduled_for=scheduled_for)
    except RuntimeError as exc:
        next_day_devotion = {"created": False, "reason": str(exc)}
        logger.exception("Could not schedule tomorrow's Campus Pulse devotion")

    logger.info(
        "Daily devotion automation completed: published=%s today_created=%s next_day_created=%s",
        devotion_result.get("published", 0),
        today_devotion.get("created", False),
        next_day_devotion.get("created", False),
    )
    return JsonResponse({
        "ok": True,
        "birthdays": birthday_result,
        "devotions": devotion_result,
        "daily_devotion": today_devotion,
        "next_day_devotion": next_day_devotion,
        "devotion_emails": devotion_email_results,
    })


def app_download(request):
    return render(request, "core/app_download.html")


@ensure_csrf_cookie
def app_profile(request):
    member_id = request.session.get("campus_pulse_member_id")
    member = JoinRequest.objects.filter(
        pk=member_id, status__in=("new", "contacted", "approved", "joined")
    ).first() if member_id else None
    if not member:
        return redirect("core:app_login")
    return render(request, "core/app_profile.html", {"app_member": member})


def app_announcements(request):
    member_id = request.session.get("campus_pulse_member_id")
    member = JoinRequest.objects.filter(
        pk=member_id, status__in=("new", "contacted", "approved", "joined")
    ).first() if member_id else None
    if not member:
        return redirect("core:app_login")
    announcements = Announcement.objects.filter(is_published=True).filter(
        Q(audience="all") | Q(audience="individual", recipient_id=member.pk)
    )
    return render(request, "core/app_announcements.html", {"announcements": announcements})


@require_GET
def firebase_push_config(request):
    public_keys = ("apiKey", "authDomain", "projectId", "messagingSenderId", "appId", "measurementId")
    config = {
        key: str(django_settings.FIREBASE_WEB_CONFIG.get(key, ""))
        for key in public_keys
        if django_settings.FIREBASE_WEB_CONFIG.get(key)
    }
    vapid_key = django_settings.FCM_VAPID_KEY
    response = HttpResponse(
        "self.CAMPUS_PULSE_FIREBASE_CONFIG = " + json.dumps(config) + ";\n"
        + "self.CAMPUS_PULSE_FCM_VAPID_KEY = " + json.dumps(vapid_key) + ";\n",
        content_type="application/javascript; charset=utf-8",
    )
    response["Cache-Control"] = "no-store"
    return response


@require_POST
def app_register_push_device(request):
    member_id = request.session.get("campus_pulse_member_id")
    member = JoinRequest.objects.filter(
        pk=member_id, status__in=("new", "contacted", "approved", "joined")
    ).first() if member_id else None
    if not member:
        return JsonResponse({"ok": False, "message": "Sign in before turning on notifications."}, status=401)
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"ok": False, "message": "The notification registration was invalid."}, status=400)
    if not isinstance(payload, dict):
        return JsonResponse({"ok": False, "message": "The notification registration was invalid."}, status=400)

    token = str(payload.get("token", "")).strip()
    platform = str(payload.get("platform", "web")).strip().lower()
    if not token or len(token) > 2048 or platform not in {"android", "web"}:
        return JsonResponse({"ok": False, "message": "The notification registration was invalid."}, status=400)
    PushDevice.objects.update_or_create(
        token=token,
        defaults={"member": member, "platform": platform},
    )
    return JsonResponse({"ok": True, "message": "Notifications are enabled on this device."})


@ensure_csrf_cookie
def app_login(request):
    member_id = request.session.get("campus_pulse_member_id")
    if member_id:
        member = JoinRequest.objects.filter(
            pk=member_id, status__in=("new", "contacted", "approved", "joined")
        ).first()
        if member:
            return redirect("core:home")
        request.session.pop("campus_pulse_member_id", None)
        request.session.pop("campus_pulse_member_name", None)
    return render(request, "core/app_login.html")


@require_POST
def app_request_login_code(request):
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"ok": False, "message": "Enter a valid email address."}, status=400)
    if not isinstance(payload, dict):
        return JsonResponse({"ok": False, "message": "Enter a valid email address."}, status=400)

    email = str(payload.get("email", "")).strip().lower()[:254]
    full_name = " ".join(str(payload.get("name", "")).split())[:120]
    birth_date_value = str(payload.get("birth_date", "")).strip()
    try:
        birth_date = date_type.fromisoformat(birth_date_value) if birth_date_value else None
    except ValueError:
        return JsonResponse({"ok": False, "message": "Enter a valid date of birth."}, status=400)
    if birth_date and (birth_date >= timezone.localdate() or birth_date.year < 1900):
        return JsonResponse({"ok": False, "message": "Enter a valid date of birth in the past."}, status=400)
    if "@" not in email or len(email) < 5:
        return JsonResponse({"ok": False, "message": "Enter a valid email address."}, status=400)

    member = JoinRequest.objects.filter(
        email__iexact=email, status__in=("new", "contacted", "approved", "joined")
    ).order_by("-created_at").first()
    if not member and not full_name:
        return JsonResponse({"ok": False, "message": "Enter your name to create your Campus Pulse account."}, status=400)
    if (not member or not member.birth_date) and not birth_date:
        return JsonResponse({"ok": False, "message": "Enter your date of birth so Campus Pulse can celebrate your birthday."}, status=400)
    member_name = member.full_name if member else full_name
    generic_response = {
        "ok": True,
        "message": "A verification code will arrive shortly if this email can be used for Campus Pulse sign-in.",
    }

    now = timezone.now()
    MemberLoginCode.objects.filter(expires_at__lt=now - timedelta(days=1)).delete()
    recent_codes = MemberLoginCode.objects.filter(email__iexact=email, created_at__gte=now - timedelta(hours=1))
    if recent_codes.filter(created_at__gte=now - timedelta(seconds=60)).exists() or recent_codes.count() >= 5:
        return JsonResponse(generic_response)

    code = f"{secrets.randbelow(1_000_000):06d}"
    login_code = MemberLoginCode.objects.create(
        email=email,
        full_name=member_name,
        birth_date=birth_date,
        code_hash=make_password(code),
        expires_at=now + timedelta(minutes=10),
    )
    try:
        send_mail(
            subject="Your Campus Pulse sign-in code",
            message=(
                f"Hello {member_name},\n\nYour Campus Pulse sign-in code is {code}. "
                "It expires in 10 minutes. If you did not request this code, you can ignore this email."
            ),
            from_email=django_settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
    except Exception:
        login_code.delete()
        return JsonResponse({"ok": False, "message": "We could not send a sign-in code right now. Please try again later."}, status=503)
    return JsonResponse(generic_response)


@require_POST
def app_verify_login_code(request):
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"ok": False, "message": "Enter the code from your email."}, status=400)
    if not isinstance(payload, dict):
        return JsonResponse({"ok": False, "message": "Enter the code from your email."}, status=400)

    email = str(payload.get("email", "")).strip().lower()[:254]
    code = str(payload.get("code", "")).strip()
    now = timezone.now()
    with transaction.atomic():
        login_code = MemberLoginCode.objects.select_for_update().filter(
            email__iexact=email,
            expires_at__gt=now,
            consumed_at__isnull=True,
            attempts__lt=5,
        ).order_by("-created_at").first()
        member = JoinRequest.objects.filter(
            email__iexact=email, status__in=("new", "contacted", "approved", "joined")
        ).order_by("-created_at").first()
        if not login_code or not check_password(code, login_code.code_hash):
            if login_code:
                login_code.attempts += 1
                login_code.save(update_fields=["attempts"])
            return JsonResponse({"ok": False, "message": "That sign-in code is invalid or expired. Request a new code and try again."}, status=400)
        if not member:
            if not login_code.full_name:
                return JsonResponse({"ok": False, "message": "Enter your name and request a new sign-in code."}, status=400)
            member = JoinRequest.objects.create(
                full_name=login_code.full_name,
                email=email,
                phone="",
                status="new",
                birth_date=login_code.birth_date,
            )
        elif not member.birth_date and login_code.birth_date:
            member.birth_date = login_code.birth_date
            member.save(update_fields=["birth_date", "updated_at"])
        login_code.verified_at = now
        login_code.consumed_at = now
        login_code.save(update_fields=["verified_at", "consumed_at"])

    request.session.cycle_key()
    request.session["campus_pulse_member_id"] = member.pk
    request.session["campus_pulse_member_email"] = member.email
    request.session["campus_pulse_member_name"] = member.full_name
    request.session.set_expiry(60 * 60 * 24 * 30)
    return JsonResponse({"ok": True, "name": member.full_name})


def about(request):
    return render(request, "core/about.html", {"stewards": about_steward_profiles()})


def leadership(request):
    leaders = Leader.objects.filter(current=True)
    return render(request, "core/leadership.html", {"leaders": leaders, "stewards": steward_profiles()})


def alumni(request):
    """Alumni hub with public registration and dashboard-managed profiles."""
    form = AlumniNetworkForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(
            request,
            "Your alumni network details have been received. The Campus Pulse team will review and follow up soon.",
        )
        return redirect("core:alumni")

    public_profiles = AlumniProfile.objects.filter(public_profile_consent=True)
    featured_alumnus = public_profiles.filter(featured_alumni=True).first() or public_profiles.first()
    legacy_profiles = public_profiles.exclude(pk=featured_alumnus.pk)[:12] if featured_alumnus else public_profiles[:12]
    legacy_years = sorted(
        {profile.graduation_year for profile in legacy_profiles if profile.graduation_year},
        reverse=True,
    )
    alumni_gallery_items = GalleryItem.objects.filter(category="alumni").exclude(photo_url="", photo="")[:8]
    alumni_events = Event.objects.filter(
        Q(title__icontains="alumni")
        | Q(title__icontains="reunion")
        | Q(title__icontains="homecoming")
        | Q(title__icontains="career")
    ).exclude(status="cancelled")[:4]

    return render(
        request,
        "core/alumni.html",
        {
            "alumni_form": form,
            "featured_alumnus": featured_alumnus,
            "legacy_profiles": legacy_profiles,
            "legacy_years": legacy_years,
            "alumni_gallery_items": alumni_gallery_items,
            "alumni_events": alumni_events,
        },
    )


def ministry_leaders(request):
    """Full ministry leadership page linked from the About stewards section."""
    ministries = Ministry.objects.filter(is_active=True).exclude(coordinator="").order_by("name")
    return render(
        request,
        "core/ministry_leaders.html",
        {
            "leaders": leader_profiles(),
            "ministries": ministries,
        },
    )


def leader_profile(request, slug):
    """Leader detail page with WhatsApp, direct call, email, and office fallback contact actions."""
    profile = next((item for item in steward_profiles() if item["slug"] == slug), None)
    if profile is None:
        return render(request, "errors/404.html", status=404)

    settings = SiteSetting.load()
    # Personal contact buttons use only the steward's own fields. Office
    # fallbacks remain separate so every leader can keep distinct contacts.
    phone = profile.get("phone")
    whatsapp = profile.get("whatsapp")
    email = profile.get("email")
    whatsapp_digits = "".join(character for character in whatsapp if character.isdigit()) if whatsapp else ""
    office_phone = settings.phone
    office_whatsapp = settings.whatsapp or settings.phone
    office_whatsapp_digits = "".join(character for character in office_whatsapp if character.isdigit()) if office_whatsapp else ""
    return render(
        request,
        "core/leader_profile.html",
        {
            "profile": profile,
            "phone": phone,
            "whatsapp_digits": whatsapp_digits,
            "email": email,
            "office_phone": office_phone,
            "office_whatsapp_digits": office_whatsapp_digits,
        },
    )



@require_GET
def bible_passage(request):
    """Fetch a public/open Bible passage for the online reader."""
    import json
    import urllib.error
    import urllib.parse
    import urllib.request

    reference = request.GET.get("reference", "John 3").strip()
    translation = request.GET.get("translation", "kjv").strip().lower() or "kjv"
    if not reference:
        return JsonResponse({"error": "Enter a Bible reference."}, status=400)

    query = urllib.parse.quote(reference)
    params = urllib.parse.urlencode(
        {
            "translation": translation,
            "single_chapter_book_matching": "indifferent",
        }
    )
    url = f"https://bible-api.com/{query}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "CampusPulseBibleReader/1.0"})

    try:
        with urllib.request.urlopen(req, timeout=12) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            payload = json.loads(exc.read().decode("utf-8"))
        except Exception:
            payload = {"error": "Passage not found."}
        return JsonResponse(payload, status=exc.code)
    except Exception:
        return JsonResponse({"error": "Bible passage service is unavailable right now."}, status=503)

    return JsonResponse(payload)

def simple_page(request, template_name="core/simple_page.html", title="Campus Pulse"):
    return render(request, template_name, {"title": title})


def the_pulse(request):
    return render(request, "core/the_pulse.html", {"title": "The Pulse", "blog_posts": pulse_blog_posts()})


def pulse_blog_detail(request, slug):
    post = next((item for item in pulse_blog_posts() if item["slug"] == slug), None)
    if not post:
        return render(request, "errors/404.html", status=404)
    related_posts = [item for item in pulse_blog_posts() if item["slug"] != slug][:3]
    return render(request, "core/pulse_blog_detail.html", {"post": post, "related_posts": related_posts})


@ensure_csrf_cookie
def games(request):
    """Website-only games hub with dashboard-monitored top scores."""
    top_scores = GameScore.objects.filter(is_public=True)[:10]
    return render(request, "core/games.html", {"title": "Games", "top_scores": top_scores})


@require_POST
def game_score_submit(request):
    """Store completed game scores so admins can monitor and reward winners."""
    member = _registered_game_player(request.POST.get("player_email", ""), request.POST.get("player_name", ""))
    if not member:
        return JsonResponse({"ok": False, "error": "Use the name and email on your Campus Pulse registration."}, status=403)
    try:
        score = int(request.POST.get("score", 0))
        streak = int(request.POST.get("streak", 0))
        questions_answered = int(request.POST.get("questions_answered", 0))
        duration_seconds = int(request.POST.get("duration_seconds", 0))
    except (TypeError, ValueError):
        return JsonResponse({"ok": False, "error": "Invalid score data."}, status=400)

    allowed_games = {choice[0] for choice in GameScore.GAME_CHOICES}
    allowed_end_reasons = {choice[0] for choice in GameScore.END_REASON_CHOICES}
    game = request.POST.get("game", "verse_rush")
    ended_reason = request.POST.get("ended_reason", "completed")
    if game not in allowed_games:
        return JsonResponse({"ok": False, "error": "Unknown game."}, status=400)
    if ended_reason not in allowed_end_reasons:
        ended_reason = "completed"

    player_name = member.full_name[:80]
    attempt_id = (request.POST.get("attempt_id") or "").strip()[:80] or None
    score = max(0, min(score, 20000))
    streak = max(0, min(streak, 100))
    questions_answered = max(0, min(questions_answered, 100))
    duration_seconds = max(0, min(duration_seconds, 900))

    defaults = {
        "game": game,
        "player_name": player_name,
        "score": score,
        "streak": streak,
        "questions_answered": questions_answered,
        "duration_seconds": duration_seconds,
        "ended_reason": ended_reason,
    }
    if attempt_id:
        score_record, created = GameScore.objects.get_or_create(attempt_id=attempt_id, defaults=defaults)
        if not created:
            score_record.game = game
            score_record.player_name = player_name
            score_record.score = max(score_record.score, score)
            score_record.streak = max(score_record.streak, streak)
            score_record.questions_answered = max(score_record.questions_answered, questions_answered)
            score_record.duration_seconds = max(score_record.duration_seconds, duration_seconds)
            score_record.ended_reason = ended_reason
            score_record.save(
                update_fields=[
                    "game",
                    "player_name",
                    "score",
                    "streak",
                    "questions_answered",
                    "duration_seconds",
                    "ended_reason",
                    "updated_at",
                ]
            )
    else:
        score_record = GameScore.objects.create(**defaults)

    top_scores = list(
        GameScore.objects.filter(is_public=True).values(
            "game",
            "player_name",
            "score",
            "streak",
            "ended_reason",
            "reward_status",
        )[:10]
    )


def _registered_game_player(email, name=""):
    email = str(email or "").strip().lower()
    if not email:
        return None
    member = JoinRequest.objects.filter(
        email__iexact=email,
        status__in=("new", "contacted", "approved", "joined"),
    ).order_by("-created_at").first()
    if not member:
        return None
    if name and " ".join(str(name).split()).casefold() != " ".join(member.full_name.split()).casefold():
        return None
    return member


@require_POST
def game_player_lookup(request):
    payload = _game_room_request_data(request)
    if payload is None:
        return JsonResponse({"ok": False, "error": "Enter the email used for Campus Pulse registration."}, status=400)
    member = _registered_game_player(payload.get("player_email", ""))
    if not member:
        return JsonResponse({"ok": False, "error": "We couldn’t find that email in registrations. Register on the Join page, then try again."}, status=404)
    return JsonResponse({"ok": True, "name": member.full_name})


def _game_room_request_data(request):
    try:
        value = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _game_room_token(request, payload=None):
    return request.headers.get("X-Game-Token", "") or (payload or {}).get("player_token", "")


@require_POST
def game_room_create(request):
    payload = _game_room_request_data(request)
    if payload is None:
        return JsonResponse({"ok": False, "error": "Send valid JSON to create a room."}, status=400)
    game = str(payload.get("game", ""))
    if game not in ROOM_GAMES:
        return JsonResponse({"ok": False, "error": "That game does not support online rooms."}, status=400)
    member = _registered_game_player(payload.get("player_email", ""), payload.get("player_name", ""))
    if not member:
        return JsonResponse({"ok": False, "error": "Use the name and email on your Campus Pulse registration."}, status=403)
    player_name = member.full_name[:80]
    player_token = secrets.token_urlsafe(32)
    for _attempt in range(5):
        code = make_room_code()
        if not GameRoom.objects.filter(code=code).exists():
            break
    else:
        return JsonResponse({"ok": False, "error": "Could not create a room. Please try again."}, status=503)
    room = GameRoom.objects.create(
        code=code,
        game=game,
        host_name=player_name,
        host_token_hash=token_hash(player_token),
        state=new_room_state(game),
        revision=1,
    )
    return JsonResponse({
        **room_payload(room, 0),
        "player_token": player_token,
        "share_url": request.build_absolute_uri(f"/games/?room={room.code}&game={room.game}"),
    })


@require_POST
def game_room_join(request):
    payload = _game_room_request_data(request)
    if payload is None:
        return JsonResponse({"ok": False, "error": "Send valid JSON to join a room."}, status=400)
    code = str(payload.get("code", "")).strip().upper()[:8]
    member = _registered_game_player(payload.get("player_email", ""), payload.get("player_name", ""))
    if not member:
        return JsonResponse({"ok": False, "error": "Use the name and email on your Campus Pulse registration."}, status=403)
    player_name = member.full_name[:80]
    player_token = secrets.token_urlsafe(32)
    with transaction.atomic():
        room = GameRoom.objects.select_for_update().filter(code=code).first()
        if not room:
            return JsonResponse({"ok": False, "error": "Room code not found."}, status=404)
        if room.status != "waiting" or room.guest_token_hash:
            return JsonResponse({"ok": False, "error": "That room already has two players or has finished."}, status=409)
        room.guest_name = player_name
        room.guest_token_hash = token_hash(player_token)
        room.status = "playing"
        room.state["started_at"] = int(timezone.now().timestamp())
        room.revision += 1
        room.save(update_fields=["guest_name", "guest_token_hash", "status", "state", "revision", "updated_at"])
    return JsonResponse({**room_payload(room, 1), "player_token": player_token})


@require_GET
def game_room_state(request, code):
    code = code.strip().upper()[:8]
    with transaction.atomic():
        room = GameRoom.objects.select_for_update().filter(code=code).first()
        if not room:
            return JsonResponse({"ok": False, "error": "Room code not found."}, status=404)
        side = player_side(room, _game_room_token(request))
        if side is None:
            return JsonResponse({"ok": False, "error": "This room link is private to its players."}, status=403)
        result = room_payload(room, side)
    return JsonResponse(result)


@require_POST
def game_room_action(request, code):
    payload = _game_room_request_data(request)
    if payload is None:
        return JsonResponse({"ok": False, "error": "Send a valid game action."}, status=400)
    with transaction.atomic():
        room = GameRoom.objects.select_for_update().filter(code=code.strip().upper()[:8]).first()
        if not room:
            return JsonResponse({"ok": False, "error": "Room code not found."}, status=404)
        side = player_side(room, _game_room_token(request, payload))
        if side is None:
            return JsonResponse({"ok": False, "error": "This room link is private to its players."}, status=403)
        error = apply_room_action(room, side, payload)
        if error:
            return JsonResponse({"ok": False, "error": error}, status=409)
        result = room_payload(room, side)
    return JsonResponse(result)
    return JsonResponse(
        {
            "ok": True,
            "id": score_record.pk,
            "message": "Score saved for dashboard review.",
            "leaderboard": top_scores,
        }
    )


def devotions(request):
    """Devotions landing page with the current featured devotion from the dashboard."""
    featured_devotional = Devotional.objects.filter(status="published", featured=True).first()
    recent_devotions = Devotional.objects.filter(status="published").exclude(
        pk=featured_devotional.pk if featured_devotional else None
    )[:4]
    return render(
        request,
        "core/devotions.html",
        {
            "title": "Devotions",
            "featured_devotional": featured_devotional,
            "recent_devotions": recent_devotions,
        },
    )


def devotional_detail(request, slug):
    """Show a published devotion with community reactions and comments."""
    devotional = get_object_or_404(Devotional, slug=slug, status="published")
    related_devotions = Devotional.objects.filter(status="published").exclude(pk=devotional.pk)[:3]
    comment_form = DevotionalCommentForm(request.POST or None)
    if request.method == "POST" and comment_form.is_valid():
        comment = comment_form.save(commit=False)
        comment.devotional = devotional
        comment.status = "pending"
        comment.save()
        messages.success(request, "Thanks for sharing. Your comment will appear after a quick review.")
        return redirect(f"{devotional.get_absolute_url()}#devotion-comments")

    visitor_key = request.session.session_key
    liked = bool(
        visitor_key
        and DevotionalReaction.objects.filter(devotional=devotional, visitor_key=visitor_key).exists()
    )
    return render(
        request,
        "core/devotional_detail.html",
        {
            "devotional": devotional,
            "related_devotions": related_devotions,
            "comment_form": comment_form,
            "approved_comments": devotional.comments.filter(status="approved"),
            "like_count": devotional.reactions.count(),
            "liked": liked,
        },
    )


@require_POST
def devotional_like(request, slug):
    devotional = get_object_or_404(Devotional, slug=slug, status="published")
    if not request.session.session_key:
        request.session.create()
    visitor_key = request.session.session_key
    reaction, created = DevotionalReaction.objects.get_or_create(
        devotional=devotional,
        visitor_key=visitor_key,
    )
    if not created:
        reaction.delete()
    return redirect(f"{devotional.get_absolute_url()}#devotion-engagement")


@require_POST
def devotional_share(request, slug):
    devotional = get_object_or_404(Devotional, slug=slug, status="published")
    Devotional.objects.filter(pk=devotional.pk).update(share_count=F("share_count") + 1)
    devotional.refresh_from_db(fields=["share_count"])
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "share_count": devotional.share_count})
    return redirect(f"{devotional.get_absolute_url()}#devotion-engagement")


def gallery(request):
    gallery_items = GalleryItem.objects.exclude(photo_url="", photo="")[:12]
    return render(request, "core/gallery.html", {"title": "Gallery", "gallery_items": gallery_items})


def testimonies(request):
    approved_testimonies = Testimony.objects.filter(approved=True)[:100]
    return render(request, "core/testimonies.html", {"testimonies": approved_testimonies})


def join(request):
    form = JoinRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your join request has been received. A Campus Pulse steward will contact you soon.")
        return redirect("core:join")
    return render(request, "core/join.html", {"form": form})


def contact(request):
    settings = SiteSetting.load()
    office_whatsapp = settings.whatsapp or settings.phone
    office_whatsapp_digits = "".join(character for character in office_whatsapp if character.isdigit()) if office_whatsapp else ""
    form = ContactMessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Message sent. The Campus Pulse team will follow up with you soon.")
        return redirect("core:contact")
    return render(
        request,
        "core/contact.html",
        {"form": form, "title": "Contact", "office_whatsapp_digits": office_whatsapp_digits},
    )


def search(request):
    """Search public Campus Pulse content without returning private member data."""
    query = request.GET.get("q", "").strip()[:120]
    results = []
    if query:
        terms = [term for term in query.split() if len(term) > 1][:8] or [query]

        def matching_query(fields):
            combined = Q()
            for term in terms:
                term_match = Q()
                for field in fields:
                    term_match |= Q(**{f"{field}__icontains": term})
                combined &= term_match
            return combined

        def add_result(kind, title, description, url):
            results.append({
                "kind": kind,
                "title": title,
                "description": " ".join((description or "").split())[:260],
                "url": url,
            })

        public_pages = [
            ("Home", "Campus Pulse is the Christian Union family at Ndejje University. Find worship, fellowship, student community, and campus ministry updates.", "core:home", "campus pulse ndejje university christian union students fellowship worship"),
            ("About Campus Pulse", "Learn about the Campus Pulse student family, its vision, leadership, and Potter's Time identity.", "core:about", "about vision purpose potter time campus pulse"),
            ("Events", "Find Campus Pulse fellowships, worship gatherings, outreach, and upcoming campus events.", "events:list", "events gathering fellowship worship outreach"),
            ("Ministries", "Explore Campus Pulse ministries and find a place to serve, grow, and connect.", "ministries:list", "ministries serve worship dance prayer media outreach"),
            ("Daily Devotions", "Read scripture-centered Campus Pulse devotions and reflections for student life.", "core:devotions", "devotions daily morning scripture bible prayer"),
            ("The Pulse", "Read Campus Pulse stories, updates, and highlights from the student community.", "core:the_pulse", "pulse stories news updates campus"),
            ("Online Bible", "Search and read Bible passages for prayer, devotion, and study.", "core:bible", "bible scripture passages study"),
            ("Notes", "Keep and review your Campus Pulse study and fellowship notes.", "core:notes", "notes study"),
            ("Games", "Play Campus Pulse games, classic board games, and live matches with friends or AI.", "core:games", "games ludo snakes ladders block blast"),
            ("Gallery", "Browse photos from Campus Pulse services, fellowships, outreach, and events.", "core:gallery", "gallery photos pictures memories"),
            ("Testimonies", "Read approved stories of faith, prayer, healing, growth, and life in the Campus Pulse community.", "core:testimonies", "testimonies stories faith prayer healing growth"),
            ("Leadership", "Meet current Campus Pulse leaders and ministry stewards.", "core:leadership", "leadership leaders stewards team"),
            ("Alumni", "Connect with the Campus Pulse alumni community and network.", "core:alumni", "alumni graduates network"),
            ("Join Campus Pulse", "Connect with the Campus Pulse family at Ndejje University.", "core:join", "join register member family"),
            ("Contact Campus Pulse", "Contact the Campus Pulse team at Ndejje University.", "core:contact", "contact email phone whatsapp location"),
        ]
        for title, description, route_name, keywords in public_pages:
            haystack = f"{title} {description} {keywords}".casefold()
            if all(term.casefold() in haystack for term in terms):
                add_result("Page", title, description, reverse(route_name))

        event_fields = ["title", "short_description", "full_description", "venue", "event_type"]
        for item in Event.objects.filter(status__in=["upcoming", "registration_open", "ongoing", "completed"]).filter(
            matching_query(event_fields)
        )[:10]:
            add_result("Event", item.title, f"{item.short_description} {item.public_date:%B %d, %Y} · {item.public_venue}", item.get_absolute_url())

        ministry_fields = ["name", "description", "purpose", "coordinator"]
        for item in Ministry.objects.filter(is_active=True).filter(matching_query(ministry_fields))[:10]:
            add_result("Ministry", item.name, item.description or item.purpose, item.get_absolute_url())

        devotion_fields = ["title", "content", "scripture_reference", "scripture_text", "author", "category"]
        for item in Devotional.objects.filter(status="published").filter(matching_query(devotion_fields))[:10]:
            add_result("Devotion", item.title, f"{item.scripture_reference} · {item.content}", item.get_absolute_url())

        testimony_fields = ["title", "testimony", "name", "category"]
        for item in Testimony.objects.filter(approved=True).filter(matching_query(testimony_fields))[:10]:
            add_result("Testimony", item.title, item.testimony, f"{reverse('core:testimonies')}#testimony-{item.pk}")

        gallery_fields = ["caption", "category"]
        for item in GalleryItem.objects.filter(matching_query(gallery_fields)).exclude(photo_url="", photo="")[:10]:
            add_result("Gallery", item.caption, f"{item.get_category_display()} · {item.date:%B %Y}", f"{reverse('core:gallery')}#gallery-item-{item.pk}")

        leader_fields = ["name", "role", "biography", "responsibilities"]
        for item in Leader.objects.filter(current=True).filter(matching_query(leader_fields)).order_by("display_order", "name")[:8]:
            add_result("Leader", item.name, f"{item.get_role_display()} · {item.biography}", reverse("core:leader_profile", kwargs={"slug": slugify(item.name)}))

        pulse_posts = pulse_blog_posts()
        for item in pulse_posts:
            haystack = f"{item['title']} {item['category']} {item['excerpt']} {item['body']}".casefold()
            if all(term.casefold() in haystack for term in terms):
                add_result("The Pulse", item["title"], item["excerpt"], reverse("core:pulse_blog_detail", kwargs={"slug": item["slug"]}))

    return render(
        request,
        "core/search.html",
        {"query": query, "results": results, "result_count": len(results)},
    )


@require_GET
def robots_txt(request):
    content = "\n".join([
        "User-agent: *",
        "Allow: /",
        "Disallow: /dashboard/",
        "Disallow: /secretary/",
        "Disallow: /treasury/",
        "Disallow: /app/login/",
        "Disallow: /app/profile/",
        "Disallow: /search/",
        f"Sitemap: {django_settings.PUBLIC_SITE_URL}/sitemap.xml",
        "",
    ])
    return HttpResponse(content, content_type="text/plain; charset=utf-8")
