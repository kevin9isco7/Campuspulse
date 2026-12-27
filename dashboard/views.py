from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.core.mail import send_mail
from django.core.management import call_command
from django import forms
from django.db import DatabaseError
from django.db import models
from django.db.models import Count
from datetime import datetime, time, timedelta
import logging
import hashlib
import hmac
from django.forms import modelform_factory
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.views.decorators.http import require_http_methods

from alumni.models import AlumniProfile
from communications.models import Announcement, ContactMessage
from communications.push import firebase_push_setup_issue, send_push_to_all_members, send_push_to_members
from core.birthday_delivery import birthday_gift_message
from core.birthday_emails import send_birthday_email
from core.models import BirthdayCelebrant, BirthdayGift, ContentBlock, GameScore, MerchandiseItem, MerchandiseOrder, PulseItem, SiteSetting
from devotions.models import Devotional, DevotionalComment
from devotions.services import generate_daily_devotion
from events.models import Event, EventRegistration
from gallery.models import GalleryItem
from leadership.models import Leader
from members.models import JoinRequest
from ministries.models import Ministry, MinistryInterest
from prayers.models import PrayerRequest
from pulse_live.models import (
    LiveChatMessage,

    LiveMeeting,
    LiveMeetingAuditLog,
    LiveMeetingReminder,
    LivePrayerPoint,
    LiveScripture,
    MeetingAttendance,
)
from pulse_live.services.live_provider import LiveProviderError, get_live_provider
from secretary.models import MeetingNote, SecretaryDocument
from testimonies.models import Testimony
from treasury.models import StoreLedger, TreasuryBudget, TreasuryTransaction

from .notifications import approval_email_preview

logger = logging.getLogger(__name__)
from .notifications import SENT, email_delivery_ready, send_approval_confirmation
from .forms import AdminAccessRequestForm, AnnouncementForm
from .models import AdminAccessRequest, EmailLog, WhatsAppLog
from .whatsapp import WHATSAPP_NOT_CONFIGURED, WHATSAPP_SENT, send_whatsapp_message, whatsapp_delivery_ready


OFFICIAL_MINISTRY_EMAIL = "campuspulseug@gmail.com"


def record_merch_order_income(order, user):
    """Create/update the treasury income record for a confirmed merch booking."""
    amount = order.internal_total_amount
    if amount <= 0:
        return None
    transaction = TreasuryTransaction.objects.filter(
        store_order=order,
        source="store",
        transaction_type="income",
    ).first()
    if not transaction:
        transaction = TreasuryTransaction.objects.create(
            store_order=order,

            source="store",
            transaction_type="income",
            title=f"Store booking - {order}",
            amount=amount,
            currency="UGX",
            transaction_date=timezone.localdate(),
            received_from_or_paid_to=order.full_name,
            payment_method="Pending collection",
            status="confirmed",
            notes="Auto-recorded when the store booking was confirmed.",
            recorded_by=user,
        )
    elif transaction.amount != amount:
        transaction.amount = amount
        transaction.title = f"Store booking - {order}"
        transaction.received_from_or_paid_to = order.full_name
        transaction.status = "confirmed"
        transaction.save(update_fields=["amount", "title", "received_from_or_paid_to", "status", "updated_at"])
    return transaction


# Central dashboard registry.
#
# Each entry powers a full CRUD section in the custom dashboard:
# - title: sidebar/page label
# - model: Django model managed by the section
# - list_fields: table columns shown on the list page
# - exclude: optional fields hidden from the generated form
# - singleton: edit one shared record instead of listing many records
SECTIONS = {
    "settings": {
        "title": "Website Settings",
        "model": SiteSetting,
        "list_fields": ["ministry_name", "slogan", "semester_theme", "email"],
        "singleton": True,

    },
    "access-requests": {
        "title": "Access Requests",
        "model": AdminAccessRequest,
        "list_fields": ["full_name", "ministry_department", "institutional_email", "status", "created_at"],
        "exclude": [],
    },
    "sent-emails": {
        "title": "Sent Emails",
        "model": EmailLog,
        "list_fields": ["recipient", "subject", "status", "related_object_label", "sent_at", "error_message"],
        "disable_create": True,
    },
    "announcements": {
        "title": "Announcements & Notifications",
        "model": Announcement,
        "fields": ["title", "message", "audience", "recipient"],
        "list_fields": ["audience", "recipient", "is_published", "recipient_count", "email_sent_count", "email_failed_count", "push_sent_count", "push_failed_count", "published_at"],
        "ordering": ["-created_at"],
    },
    "sent-whatsapp": {
        "title": "Sent WhatsApp",
        "model": WhatsAppLog,
        "list_fields": ["recipient_name", "recipient_phone", "status", "related_object_label", "sent_at", "error_message"],
        "disable_create": True,
    },
    "secretary-documents": {
        "title": "Secretary Records & Decisions",
        "model": SecretaryDocument,
        "fields": ["title", "category", "document_date", "owner_role", "summary", "is_active"],
        "list_fields": ["title", "category", "document_date", "owner_role", "summary", "is_active"],
        "show_in_sidebar": False,
    },
    "meeting-notes": {
        "title": "Meeting Notes",
        "model": MeetingNote,
        "list_fields": ["title", "meeting_type", "meeting_date", "created_by", "is_active"],
        "exclude": ["created_by"],
        "show_in_sidebar": False,
    },
    "live-meetings": {
        "title": "Pulse Live Meetings",

        "model": LiveMeeting,
        "ordering": ["-start_datetime"],
        "fields": [
            "title",
            "short_description",
            "full_description",
            "meeting_type",
            "banner_image",
            "banner_image_url",
            "host",
            "co_hosts",
            "start_datetime",
            "end_datetime",
            "timezone",
            "status",
            "visibility",
            "requires_authentication",
            "requires_approval",
            "maximum_participants",
            "allow_camera",
            "allow_microphone",
            "allow_screen_share",
            "allow_chat",
            "allow_reactions",
            "allow_raise_hand",
            "enable_prayer_panel",
            "enable_scripture_panel",
            "enable_notes",
            "record_attendance",
            "chat_history_enabled",
            "summary",
            "main_scripture",
            "key_prayer_themes",
            "main_discussion_points",
            "announcements",

            "follow_up_actions",
            "next_meeting",
        ],
        "list_fields": [
            "meeting_type",
            "start_datetime",
            "end_datetime",
            "host",
            "status",
            "visibility",
            "requires_approval",
            "maximum_participants",
        ],
    },
    "live-attendance": {
        "title": "Pulse Live Attendance",
        "model": MeetingAttendance,
        "ordering": ["-joined_at", "-created_at"],
        "list_fields": [
            "meeting",
            "user",
            "guest_name",
            "joined_at",
            "left_at",
            "duration_seconds",
            "attendance_status",
            "role_in_meeting",
            "awaiting_approval",
        ],
        "disable_create": True,
    },
    "live-prayer-points": {
        "title": "Pulse Live Prayer Points",
        "model": LivePrayerPoint,
        "ordering": ["meeting", "order", "created_at"],

        "fields": ["meeting", "title", "content", "order", "active", "highlighted", "completed"],
        "list_fields": ["meeting", "title", "order", "active", "highlighted", "completed"],
    },
    "live-scriptures": {
        "title": "Pulse Live Scriptures",
        "model": LiveScripture,
        "ordering": ["-created_at"],
        "fields": ["meeting", "reference", "text", "note", "highlighted"],
        "list_fields": ["meeting", "reference", "highlighted", "created_at"],
    },
    "live-reminders": {
        "title": "Pulse Live Reminders",
        "model": LiveMeetingReminder,
        "ordering": ["-created_at"],
        "list_fields": ["meeting", "user", "remind_on_site", "acknowledged", "created_at"],
        "disable_create": True,
    },
    "live-chat": {
        "title": "Pulse Live Chat",
        "model": LiveChatMessage,
        "ordering": ["-created_at"],
        "list_fields": ["meeting", "sender", "guest_name", "message", "deleted_by_moderator", "created_at"],
        "disable_create": True,
    },
    "live-audit": {
        "title": "Pulse Live Audit Logs",
        "model": LiveMeetingAuditLog,
        "ordering": ["-created_at"],
        "list_fields": ["meeting", "actor", "action", "details", "ip_address", "created_at"],
        "disable_create": True,
    },
    "pulse": {
        "title": "The Pulse",
        "model": PulseItem,
        "list_fields": ["label", "title", "detail", "image_url", "is_active"],

    },
    "merchandise": {
        "title": "Store Items",
        "model": MerchandiseItem,
        "list_fields": ["name", "category", "is_active", "display_order"],
    },
    "merch-orders": {
        "title": "Store Bookings",
        "model": MerchandiseOrder,
        "list_fields": ["item", "full_name", "phone", "color", "size", "quantity", "internal_total_amount", "payment_state", "status", "created_at"],
    },
    "birthdays": {
        "title": "Birthday Celebrants",
        "model": BirthdayCelebrant,
        "fields": [
            "leader_profile",
            "full_name",
            "email",
            "birth_date",
            "photo_url",
            "ministry_role",
            "celebration_note",
            "gift_phone",
            "allow_public_birthday_contact",
            "is_active",
            "display_order",
        ],
        "list_fields": ["leader_profile", "full_name", "email", "birth_date", "ministry_role", "allow_public_birthday_contact", "last_birthday_email_year", "is_active", "display_order"],
    },
    "birthday-gifts": {
        "title": "Birthday Gifts",
        "model": BirthdayGift,
        "list_fields": ["celebrant", "giver_name", "giver_phone", "giver_email", "gift_type", "message", "status", "created_at"],
    },
    "game-scores": {

        "title": "Game Scores",
        "model": GameScore,
        "ordering": ["-score", "duration_seconds", "created_at"],
        "list_fields": [
            "game",
            "player_name",
            "score",
            "streak",
            "questions_answered",
            "duration_seconds",
            "ended_reason",
            "reward_status",
            "is_public",
            "created_at",
        ],
        "disable_create": True,
    },
    "page-content": {
        "title": "Page Content",
        "model": ContentBlock,
        "list_fields": ["page", "label", "key", "content_type", "updated_at"],
        "show_in_sidebar": False,
    },
    "events": {
        "title": "Events",
        "model": Event,
        "list_fields": ["title", "event_type", "date", "venue", "status", "featured_event"],
        "exclude": ["created_by"],
    },
    "event-registrations": {
        "title": "Event Registrations",
        "model": EventRegistration,
        "list_fields": ["event", "full_name", "email", "phone", "status", "created_at"],
    },
    "ministries": {

        "title": "Ministries",
        "model": Ministry,
        "list_fields": ["name", "coordinator", "status", "is_active"],
    },
    "ministry-videos": {
        "title": "Ministry Videos",
        "model": Ministry,
        "list_fields": ["name", "show_video_section", "video_title", "culture_video_title", "growth_video_title"],
        "fields": [
            "show_video_section",
            "video_title",
            "video_url",
            "video_thumbnail_url",
            "culture_video_title",
            "culture_video_url",
            "culture_video_thumbnail_url",
            "growth_video_title",
            "growth_video_url",
            "growth_video_thumbnail_url",
        ],
        "disable_create": True,
    },
    "ministry-interests": {
        "title": "Ministry Interests",
        "model": MinistryInterest,
        "list_fields": ["ministry", "full_name", "email", "phone", "status"],
    },
    "devotions": {
        "title": "Daily Devotions",
        "model": Devotional,
        "list_fields": [
            "title",
            "author",
            "publication_date",
            "scheduled_for",

            "status",
            "featured",
            "like_count",
            "comment_count",
            "share_count",
        ],
    },
    "devotion-comments": {
        "title": "Devotion Comments",
        "model": DevotionalComment,
        "list_fields": ["devotional", "name", "body", "status", "created_at"],
        "disable_create": True,
    },
    "prayer-requests": {
        "title": "Prayer Requests",
        "model": PrayerRequest,
        "list_fields": ["name", "anonymous", "private", "status", "assigned_prayer_leader", "created_at"],
    },
    "testimonies": {
        "title": "Testimonies",
        "model": Testimony,
        "list_fields": ["name", "title", "category", "approved", "featured"],
    },
    "gallery": {
        "title": "Gallery",
        "model": GalleryItem,
        "list_fields": ["caption", "event", "category", "date", "featured"],
    },
    "leadership": {
        "title": "Stewards / Leaders",
        "model": Leader,
        "list_fields": ["name", "role", "email", "whatsapp", "phone", "current", "display_order"],
    },
    "alumni": {
        "title": "Alumni Profiles",

        "model": AlumniProfile,
        "list_fields": [
            "full_name",
            "graduation_year",
            "former_ministry_role",
            "current_profession",
            "phone",
            "whatsapp",
            "email",
            "public_profile_consent",
            "featured_alumni",
        ],
        "show_in_sidebar": False,
    },
    "members": {
        "title": "Members",
        "model": JoinRequest,
        "list_fields": ["full_name", "email", "birth_date", "phone", "ministry_interests", "status"],
    },
    "contact-messages": {
        "title": "Contact Messages",
        "model": ContactMessage,
        "list_fields": ["name", "email", "subject", "handled", "created_at"],
    },
}


PAGE_EDITORS = [
    {"slug": "home", "title": "Home Page", "page": "Home", "public_url_name": "core:home"},
    {"slug": "about", "title": "About Us Page", "page": "About", "public_url_name": "core:about"},
    {"slug": "ministries", "title": "Ministries Page", "page": "Ministries", "public_url_name": "ministries:list"},
    {"slug": "events", "title": "Events Pages", "page": "Events", "public_url_name": "events:list"},
    {"slug": "pulse", "title": "The Pulse Page", "page": "Pulse Page", "public_url_name": "core:the_pulse"},
    {"slug": "devotions", "title": "Devotions Page", "page": "Devotions", "public_url_name": "core:devotions"},
    {"slug": "bible", "title": "Bible Page", "page": "Bible", "public_url_name": "core:bible"},

    {"slug": "notes", "title": "Notes Page", "page": "Notes", "public_url_name": "core:notes"},
    {"slug": "gallery", "title": "Gallery Page", "page": "Gallery", "public_url_name": "core:gallery"},
    {"slug": "leadership", "title": "Leadership Page", "page": "Leadership", "public_url_name": "core:leadership"},
    {
        "slug": "ministry-leaders",
        "title": "Ministry Leaders Page",
        "page": "Ministry Leaders",
        "public_url_name": "core:ministry_leaders",
    },
    {"slug": "alumni", "title": "Alumni Page", "page": "Alumni", "public_url_name": "core:alumni"},
    {"slug": "join", "title": "Join Page", "page": "Join", "public_url_name": "core:join"},
    {"slug": "contact", "title": "Contact Us Page", "page": "Contact", "public_url_name": "core:contact"},
]


PAGE_EDITOR_HELPERS = {
    "home": [
        {"label": "Website settings", "section": "settings", "note": "Logo, official contacts, WhatsApp group, footer, and ministry identity."},
        {"label": "Pulse strip items", "section": "pulse-items", "note": "Homepage quick updates shown under the hero."},
        {"label": "Store products", "section": "merch-items", "note": "Shirts, jumpers, hoodies, prices, and mockup image URLs."},
        {"label": "Store bookings", "section": "merch-orders", "note": "Students who booked ministry wear."},
        {"label": "Birthday celebrants", "section": "birthdays", "note": "People shown in the homepage birthday celebration section."},
        {"label": "Birthday gifts", "section": "birthday-gifts", "note": "Messages, rewards, and gift follow-up submitted by visitors."},
    ],
    "about": [
        {"label": "Steward profiles", "section": "leadership", "note": "Names, roles, images, bios, email, WhatsApp, and calls."},
    ],
    "ministries": [
        {"label": "Ministries", "section": "ministries", "note": "Cards, images, ministry pages, coordinators, videos, and hide/show."},
        {"label": "Ministry interests", "section": "ministry-interests", "note": "Students who asked to join a ministry."},
    ],
    "events": [
        {"label": "Events", "section": "events", "note": "Event posters, banners, videos, dates, descriptions, and registration settings."},
        {"label": "Event registrations", "section": "event-registrations", "note": "Students registered for events."},
    ],

    "pulse": [
        {"label": "Pulse strip items", "section": "pulse-items", "note": "Short announcements and movement updates."},
        {"label": "Testimonies", "section": "testimonies", "note": "Stories and approved testimonies shown around the site."},
    ],
    "devotions": [
        {"label": "Devotions", "section": "devotions", "note": "Daily devotional title, scripture, body, author, image URL, and featured status."},
    ],
    "gallery": [
        {"label": "Gallery items", "section": "gallery", "note": "Replace visible gallery photos, categories, titles, dates, and image URLs."},
    ],
    "leadership": [
        {"label": "Steward profiles", "section": "leadership", "note": "Every leader profile and contact detail."},
    ],
    "ministry-leaders": [
        {"label": "Steward profiles", "section": "leadership", "note": "The people listed on the ministry leaders page."},
        {"label": "Ministries", "section": "ministries", "note": "Department names and coordinators connected to this page."},
    ],
    "alumni": [
        {"label": "Alumni profiles", "section": "alumni", "note": "Alumni spotlight, legacy cards, images, testimony, and contact details."},
    ],
    "join": [
        {"label": "Members", "section": "members", "note": "Join requests, approvals, and welcome messages."},
    ],
    "contact": [
        {"label": "Website settings", "section": "settings", "note": "Office email, phone, WhatsApp, and social/contact identity."},
        {"label": "Contact messages", "section": "contact-messages", "note": "Messages sent from the contact page."},
    ],
}


PAGE_CONTENT_DEFINITIONS = [
    ("Home", "home.hero.background", "Hero background image URL", ContentBlock.URL, "", 10),
    ("Home", "home.hero.label", "Hero label", ContentBlock.SHORT_TEXT, "Christian Union - Ndejje University", 20),
    ("Home", "home.hero.tagline", "Hero tagline", ContentBlock.SHORT_TEXT, "A generation set apart to make a difference.", 30),
    ("Home", "home.hero.copy", "Hero supporting copy", ContentBlock.LONG_TEXT, "A Christ-centered family raising students to encounter God, discover purpose, grow spiritually, and impact their generation.", 40),

    ("Home", "home.hero.primary_button", "Hero primary button", ContentBlock.SHORT_TEXT, "Join the Family", 50),
    ("Home", "home.hero.secondary_button", "Hero secondary button", ContentBlock.SHORT_TEXT, "Discover Campus Pulse", 60),
    ("Home", "home.about.image", "About section image", ContentBlock.URL, "", 115),
    ("Home", "home.about.eyebrow", "About section eyebrow", ContentBlock.SHORT_TEXT, "Welcome Home", 80),
    ("Home", "home.about.title", "About section title", ContentBlock.SHORT_TEXT, "More than a ministry. We are family.", 90),
    ("Home", "home.about.lead", "About section lead", ContentBlock.LONG_TEXT, "Campus Pulse is more than a weekly gathering; it is a movement of young people passionately pursuing the presence of God.", 100),
    ("Home", "home.about.copy", "About section copy", ContentBlock.LONG_TEXT, "Here, students find a safe space to grow, ask hard questions, discover calling, and build relationships that last beyond campus life.", 110),
    ("Home", "home.about.card_text", "About image card text", ContentBlock.SHORT_TEXT, "Once a Pulser, always family.", 120),
    ("Home", "home.about.card_meta", "About image card meta", ContentBlock.SHORT_TEXT, "Est. 2024", 130),
    ("Home", "home.event_board.eyebrow", "Event board eyebrow", ContentBlock.SHORT_TEXT, "Upcoming Events", 140),
    ("Home", "home.event_board.title", "Event board title", ContentBlock.SHORT_TEXT, "Gatherings with a date and place.", 150),
    ("Home", "home.event_board.copy", "Event board copy", ContentBlock.LONG_TEXT, "Picnics, bonfires, services, fellowships, and other physical gatherings stay here so students know exactly where to go.", 160),
    ("Home", "home.sunday_fellowship.image", "Sunday fellowship image URL", ContentBlock.URL, "", 170),
    ("Home", "home.sunday_fellowship.eyebrow", "Sunday fellowship eyebrow", ContentBlock.SHORT_TEXT, "Weekly Fellowship", 180),
    ("Home", "home.sunday_fellowship.title", "Sunday fellowship title", ContentBlock.SHORT_TEXT, "Sunday Fellowship", 190),
    ("Home", "home.sunday_fellowship.copy", "Sunday fellowship copy", ContentBlock.LONG_TEXT, "Every Sunday, the Campus Pulse family gathers for worship, Word, prayer, testimony, and fellowship. Come ready to encounter God, connect with people, and start the week with the family.", 200),
    ("Home", "home.sunday_fellowship.time", "Sunday fellowship time", ContentBlock.SHORT_TEXT, "Every Sunday at 9:00 AM", 210),
    ("Home", "home.sunday_fellowship.location", "Sunday fellowship location", ContentBlock.SHORT_TEXT, "Christian Union, Ndejje University", 220),
    ("Home", "home.sunday_fellowship.button", "Sunday fellowship button", ContentBlock.SHORT_TEXT, "Plan your visit", 230),
    ("Home", "home.dance_class.image", "Dance class image URL", ContentBlock.URL, "", 240),
    ("Home", "home.dance_class.eyebrow", "Dance class eyebrow", ContentBlock.SHORT_TEXT, "New Class", 250),
    ("Home", "home.dance_class.title", "Dance class title", ContentBlock.SHORT_TEXT, "Dance class is now open.", 260),
    ("Home", "home.dance_class.copy", "Dance class copy", ContentBlock.LONG_TEXT, "Train, grow, and serve through movement. Campus Pulse Dance Class is for students who want to build skill, confidence, discipline, and worship expression in a family environment.", 270),
    ("Home", "home.dance_class.schedule", "Dance class schedule", ContentBlock.SHORT_TEXT, "Weekly rehearsals and ministry training", 280),
    ("Home", "home.dance_class.button", "Dance class button", ContentBlock.SHORT_TEXT, "Join Dance Class", 290),
    ("Home", "home.events.eyebrow", "Events eyebrow", ContentBlock.SHORT_TEXT, "Gatherings", 320),
    ("Home", "home.events.title", "Events title", ContentBlock.SHORT_TEXT, "Moments that become markers.", 330),
    ("Home", "home.events.button", "Events button", ContentBlock.SHORT_TEXT, "View Events", 340),
    ("Home", "home.events.featured_label", "Featured event label", ContentBlock.SHORT_TEXT, "Featured Event", 350),
    ("Home", "home.events.featured_title", "Featured event fallback title", ContentBlock.SHORT_TEXT, "Bonfire Night", 360),
    ("Home", "home.events.featured_copy", "Featured event fallback copy", ContentBlock.LONG_TEXT, "Praise, worship, testimonies around the fire, Word, prayer, live band, poetry, and family fellowship.", 370),
    ("Home", "home.events.featured_button", "Featured event button", ContentBlock.SHORT_TEXT, "Register Interest", 380),
    ("Home", "home.birthdays.eyebrow", "Birthdays eyebrow", ContentBlock.SHORT_TEXT, "Family Celebrations", 390),
    ("Home", "home.birthdays.title", "Birthdays title", ContentBlock.SHORT_TEXT, "Celebrate the Pulse family.", 400),
    ("Home", "home.birthdays.copy", "Birthdays copy", ContentBlock.LONG_TEXT, "Honor Campus Pulse members on their birthday with a message, prayer, gift, airtime, or any blessing the team can help coordinate.", 410),

    ("Home", "home.birthdays.button", "Birthdays button", ContentBlock.SHORT_TEXT, "Send a birthday gift", 420),
    ("Home", "home.blog.eyebrow", "Blog section eyebrow", ContentBlock.SHORT_TEXT, "The Pulse Blog", 430),
    ("Home", "home.blog.title", "Blog section title", ContentBlock.SHORT_TEXT, "Stories, updates, and ministry life.", 440),
    ("Home", "home.blog.copy", "Blog section copy", ContentBlock.LONG_TEXT, "Announcements, semester reflections, ministry stories, and movement updates live here instead of being mixed with event registration cards.", 450),
    ("Home", "home.store.eyebrow", "Store eyebrow", ContentBlock.SHORT_TEXT, "Campus Store", 460),
    ("Home", "home.store.title", "Store title", ContentBlock.SHORT_TEXT, "Wear the movement.", 470),
    ("Home", "home.store.copy", "Store copy", ContentBlock.LONG_TEXT, "Book Campus Pulse shirts, jumpers, hoodies, and ministry wear. The store team will confirm your size, order details, and collection plan.", 480),
    ("Home", "home.store.button", "Store button", ContentBlock.SHORT_TEXT, "Book merch", 490),
    ("About", "about.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
    ("About", "about.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "About Us", 20),
    ("About", "about.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Our Story. His Glory.", 30),
    ("About", "about.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "A generation awakened. A movement born on campus, echoing through eternity. This is the heartbeat of Campus Pulse.", 40),
    ("About", "about.genesis.image", "Genesis image URL", ContentBlock.URL, "", 50),
    ("About", "about.genesis.eyebrow", "Genesis eyebrow", ContentBlock.SHORT_TEXT, "The Genesis", 60),
    ("About", "about.genesis.title", "Genesis title", ContentBlock.SHORT_TEXT, "It began as a stirring.", 70),
    ("About", "about.genesis.copy", "Genesis copy", ContentBlock.LONG_TEXT, "Rooted at Ndejje University, Campus Pulse was birthed from a simple, profound desire: to see students experience the raw, transformative power of God amidst the noise of campus life.", 80),
    ("About", "about.vision.title", "Vision title", ContentBlock.SHORT_TEXT, "Our Vision", 90),
    ("About", "about.vision.copy", "Vision copy", ContentBlock.LONG_TEXT, "To raise a generation of bold, kingdom-minded leaders who transform their campuses and communities.", 100),
    ("About", "about.mission.title", "Mission title", ContentBlock.SHORT_TEXT, "Our Mission", 110),
    ("About", "about.mission.copy", "Mission copy", ContentBlock.LONG_TEXT, "To ignite a relentless passion for Christ through deep fellowship, unapologetic truth, and empowered living.", 120),
    ("About", "about.dna.eyebrow", "DNA eyebrow", ContentBlock.SHORT_TEXT, "The Pulse DNA", 130),
    ("About", "about.dna.title", "DNA title", ContentBlock.SHORT_TEXT, "The culture we carry.", 140),
    ("About", "about.stewards.eyebrow", "Stewards eyebrow", ContentBlock.SHORT_TEXT, "The Stewards", 150),
    ("About", "about.stewards.title", "Stewards title", ContentBlock.SHORT_TEXT, "Meet the voices leading the charge.", 160),
    ("About", "about.cta.eyebrow", "CTA eyebrow", ContentBlock.SHORT_TEXT, "Take Your Place", 170),
    ("About", "about.cta.title", "CTA title", ContentBlock.SHORT_TEXT, "Don't just watch. Join the movement.", 180),
    ("Ministries", "ministries.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
    ("Ministries", "ministries.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Ministries", 20),
    ("Ministries", "ministries.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Find your place in the family.", 30),
    ("Ministries", "ministries.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "We are one body with many parts. Discover where your gifts align with God's purpose. Every ministry is a vital pulse in this movement.", 40),
    ("Ministries", "ministries.featured.image", "Featured ministry image URL", ContentBlock.URL, "", 50),
    ("Ministries", "ministries.featured.label", "Featured ministry label", ContentBlock.SHORT_TEXT, "Featured", 60),
    ("Ministries", "ministries.featured.title", "Featured ministry title", ContentBlock.SHORT_TEXT, "Kinetic Praise", 70),
    ("Ministries", "ministries.featured.copy", "Featured ministry copy", ContentBlock.LONG_TEXT, "The Dance Ministry is a frontline expression of joy and warfare. We use urban choreography, contemporary movement, and raw energy to communicate the Gospel and set atmospheres ablaze.", 80),
    ("Ministries", "ministries.featured.button", "Featured ministry button", ContentBlock.SHORT_TEXT, "Join Movement", 90),

    ("Events", "events.colour.previous.image", "Colour Festival previous image URL", ContentBlock.URL, "", 10),
    ("Events", "events.colour.previous.title", "Colour Festival previous title", ContentBlock.SHORT_TEXT, "Colour Festival Highlights", 20),
    ("Events", "events.colour.previous.date", "Colour Festival previous date label", ContentBlock.SHORT_TEXT, "Previous Colour Festival", 30),
    ("Events", "events.colour.previous.copy", "Colour Festival previous intro", ContentBlock.LONG_TEXT, "The last Colour Festival brought students together for worship, games, creative moments, outreach, and joy across campus.", 40),
    ("Events", "events.colour.previous.memory", "Colour Festival previous story", ContentBlock.LONG_TEXT, "Students came in white, left covered in colour, and carried home stories of worship, laughter, friendship, and bold campus witness.", 50),
    ("Events", "events.mission.about.eyebrow", "Mission Week about eyebrow", ContentBlock.SHORT_TEXT, "What Mission Week Means", 60),
    ("Events", "events.mission.about.title", "Mission Week about title", ContentBlock.SHORT_TEXT, "Faith leaves the room and serves the campus.", 70),
    ("Events", "events.mission.about.lead", "Mission Week about lead", ContentBlock.LONG_TEXT, "Mission Week is a semester rhythm where Campus Pulse steps out together to love, serve, pray, share the gospel, and make Christ visible across campus and beyond.", 80),
    ("Events", "events.mission.about.copy", "Mission Week about copy", ContentBlock.LONG_TEXT, "As a ministry, we take part fully because mission is not an extra activity; it is part of our identity. We prepare students to carry compassion, boldness, practical service, and the message of Jesus into real places where people can be seen, heard, and helped.", 90),
    ("Events", "events.mission.previous.photo_1.image", "Mission Week previous photo 1 URL", ContentBlock.URL, "", 100),
    ("Events", "events.mission.previous.photo_1.caption", "Mission Week previous photo 1 caption", ContentBlock.SHORT_TEXT, "Campus outreach", 110),
    ("Events", "events.mission.previous.photo_2.image", "Mission Week previous photo 2 URL", ContentBlock.URL, "", 120),
    ("Events", "events.mission.previous.photo_2.caption", "Mission Week previous photo 2 caption", ContentBlock.SHORT_TEXT, "Prayer and fellowship", 130),
    ("Events", "events.mission.previous.photo_3.image", "Mission Week previous photo 3 URL", ContentBlock.URL, "", 140),
    ("Events", "events.mission.previous.photo_3.caption", "Mission Week previous photo 3 caption", ContentBlock.SHORT_TEXT, "Serving together", 150),
    ("Pulse Page", "pulse.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
    ("Pulse Page", "pulse.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "The Hub", 20),
    ("Pulse Page", "pulse.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "The Pulse", 30),
    ("Pulse Page", "pulse.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "The digital heartbeat of Campus Pulse: devotionals, testimonies, announcements, scripture, prayer focus, and movement updates.", 40),
    ("Pulse Page", "pulse.blog.welcome-september.image", "Welcome September image URL", ContentBlock.URL, "https://campus-pulse-lac.vercel.app/static/img/posters/welcome-september-2026.jpeg", 50),
    ("Pulse Page", "pulse.blog.welcome-september.category", "Welcome September category", ContentBlock.SHORT_TEXT, "Blog Update", 60),
    ("Pulse Page", "pulse.blog.welcome-september.title", "Welcome September title", ContentBlock.SHORT_TEXT, "Welcome to September", 70),
    ("Pulse Page", "pulse.blog.welcome-september.excerpt", "Welcome September excerpt", ContentBlock.LONG_TEXT, "A new month for connection, growth, worship, and family.", 80),
    ("Pulse Page", "pulse.blog.welcome-september.author", "Welcome September author", ContentBlock.SHORT_TEXT, "Campus Pulse Team", 90),
    ("Pulse Page", "pulse.blog.welcome-september.read_time", "Welcome September read time", ContentBlock.SHORT_TEXT, "4 min read", 100),
    ("Pulse Page", "pulse.blog.welcome-september.body", "Welcome September full story", ContentBlock.LONG_TEXT, "September is more than another page on the calendar for Campus Pulse. It is a fresh invitation to gather, grow, serve, and carry the presence of God into ordinary campus life.\n\nThis month, we are leaning into connection: welcoming new students, strengthening friendships, making room for ministry teams to serve with joy, and helping every student find a place in the family.\n\nAs the semester moves, stay close to the Pulse. Watch for fellowship updates, ministry moments, devotionals, dance class, prayer gatherings, and opportunities to serve. You are not just invited to attend; you are invited to belong.", 110),
    ("Pulse Page", "pulse.blog.mission-week-story.image", "Mission Week image URL", ContentBlock.URL, "https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-3.png", 120),
    ("Pulse Page", "pulse.blog.mission-week-story.category", "Mission Week category", ContentBlock.SHORT_TEXT, "Mission Story", 130),
    ("Pulse Page", "pulse.blog.mission-week-story.title", "Mission Week title", ContentBlock.SHORT_TEXT, "Mission Week: Why We Go", 140),
    ("Pulse Page", "pulse.blog.mission-week-story.excerpt", "Mission Week excerpt", ContentBlock.LONG_TEXT, "What Mission Week means, what God did, and how students are learning to serve beyond the room.", 150),
    ("Pulse Page", "pulse.blog.mission-week-story.author", "Mission Week author", ContentBlock.SHORT_TEXT, "Campus Pulse Outreach", 160),
    ("Pulse Page", "pulse.blog.mission-week-story.read_time", "Mission Week read time", ContentBlock.SHORT_TEXT, "5 min read", 170),
    ("Pulse Page", "pulse.blog.mission-week-story.body", "Mission Week full story", ContentBlock.LONG_TEXT, "Mission Week is one of the ways Campus Pulse remembers that ministry does not end when the service closes. We pray, serve, speak, listen, and step into the real spaces where students need hope.\n\nDuring Mission Week, the family moves together through outreach, prayer walks, gospel conversations, practical service, and moments of encouragement. It trains students to carry compassion with courage and truth with love.\n\nEvery semester, Mission Week gives us a rhythm of obedience. We look back at what God has done, prepare for what is ahead, and welcome every willing student to participate in the work of reaching people with Christ.", 180),
    ("Pulse Page", "pulse.blog.ministry-stories.image", "Ministry stories image URL", ContentBlock.URL, "https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-3.png", 190),
    ("Pulse Page", "pulse.blog.ministry-stories.category", "Ministry stories category", ContentBlock.SHORT_TEXT, "Ministry Stories", 200),

    ("Pulse Page", "pulse.blog.ministry-stories.title", "Ministry stories title", ContentBlock.SHORT_TEXT, "Life Inside the Departments", 210),
    ("Pulse Page", "pulse.blog.ministry-stories.excerpt", "Ministry stories excerpt", ContentBlock.LONG_TEXT, "Stories from dance, worship, hospitality, prayer, media, outreach, and leadership teams.", 220),
    ("Pulse Page", "pulse.blog.ministry-stories.author", "Ministry stories author", ContentBlock.SHORT_TEXT, "Campus Pulse Ministries", 230),
    ("Pulse Page", "pulse.blog.ministry-stories.read_time", "Ministry stories read time", ContentBlock.SHORT_TEXT, "6 min read", 240),
    ("Pulse Page", "pulse.blog.ministry-stories.body", "Ministry stories full story", ContentBlock.LONG_TEXT, "Campus Pulse is one family with many serving hands. Every department carries a different expression of the same heartbeat: worship, discipleship, welcome, prayer, creativity, care, and leadership.\n\nDance helps students express worship through movement. Worship leads the room into surrender. Hospitality makes people feel seen. Media preserves the story. Outreach takes the family beyond itself. Leadership keeps the vision steady.\n\nThese ministry stories help students understand where they can serve, grow, and belong. Your gift has a place here, and your service can become part of someone else's testimony.", 250),
    ("Devotions", "devotions.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
    ("Devotions", "devotions.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Today's Word", 20),
    ("Devotions", "devotions.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "The Art of Stillness.", 30),
    ("Devotions", "devotions.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "Be still, and know that I am God. I will be exalted among the nations, I will be exalted in the earth!", 40),
    ("Devotions", "devotions.hero.reference", "Hero scripture reference", ContentBlock.SHORT_TEXT, "Psalm 46:10", 50),
    ("Bible", "bible.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "The Word", 10),
    ("Bible", "bible.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Read scripture online.", 20),
    ("Bible", "bible.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "Open a passage, move chapter by chapter, or search the verse you need for prayer, devotion, and study.", 30),
    ("Notes", "notes.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Personal Notes", 10),
    ("Notes", "notes.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Write what God is saying.", 20),
    ("Notes", "notes.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "Capture sermon points, prayer burdens, meeting reminders, and personal reflections. Notes are saved on this device.", 30),
    ("Gallery", "gallery.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
    ("Gallery", "gallery.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Life at Campus Pulse", 20),
    ("Gallery", "gallery.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Moments of Impact", 30),
    ("Gallery", "gallery.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "Witness the movement. A visual archive of transformed lives, dynamic worship, and kingdom impact across campuses worldwide.", 40),
    ("Leadership", "leadership.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Our Stewards", 10),
    ("Leadership", "leadership.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Guiding & serving the pulse.", 20),
    ("Leadership", "leadership.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "Meet the dedicated stewards committed to leading this generation into a deeper, authentic encounter with God. We lead from our knees.", 30),
    ("Leadership", "leadership.leads.eyebrow", "Visionary leads eyebrow", ContentBlock.SHORT_TEXT, "Visionary Leads", 40),
    ("Leadership", "leadership.leads.title", "Visionary leads title", ContentBlock.SHORT_TEXT, "Leading the charge.", 50),
    ("Leadership", "leadership.team.eyebrow", "Core team eyebrow", ContentBlock.SHORT_TEXT, "The Core Team", 60),
    ("Leadership", "leadership.team.title", "Core team title", ContentBlock.SHORT_TEXT, "Department stewards.", 70),
    ("Ministry Leaders", "ministry_leaders.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
    ("Ministry Leaders", "ministry_leaders.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Ministry Leaders", 20),
    ("Ministry Leaders", "ministry_leaders.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "The hands serving the house.", 30),
    ("Ministry Leaders", "ministry_leaders.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "Meet the students and stewards carrying Campus Pulse through worship, prayer, media, hospitality, outreach, and every department of the movement.", 40),
    ("Alumni", "alumni.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
    ("Alumni", "alumni.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "The Movement Continues", 20),
    ("Alumni", "alumni.hero.kicker", "Hero family line", ContentBlock.SHORT_TEXT, "Once a Pulser, Always Family.", 30),
    ("Alumni", "alumni.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "The campus changes. The family remains.", 40),

    ("Alumni", "alumni.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "You were formed here. Now, you lead out there. Reconnect with the movement, invest in the next generation, and ensure the pulse never stops.", 50),
    ("Alumni", "alumni.story.eyebrow", "Story eyebrow", ContentBlock.SHORT_TEXT, "Our Alumni Story", 60),
    ("Alumni", "alumni.story.title", "Story title", ContentBlock.SHORT_TEXT, "Graduation is not goodbye.", 70),
    ("Alumni", "alumni.story.copy", "Story copy", ContentBlock.LONG_TEXT, "Graduation may mark the end of university life, but it should never mark the end of the relationships, spiritual family, and Kingdom purpose developed through Campus Pulse.", 80),
    ("Alumni", "alumni.join.title", "Join section title", ContentBlock.SHORT_TEXT, "You may have left campus. But you never left the family.", 90),
    ("Alumni", "alumni.join.copy", "Join section copy", ContentBlock.LONG_TEXT, "Stay connected. Share your journey. Mentor another generation. Continue carrying the Pulse.", 100),
    ("Join", "join.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
    ("Join", "join.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Join the Family", 20),
    ("Join", "join.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Take your place in the movement.", 30),
    ("Join", "join.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "Tell us where you are and how you want to connect. A steward will reach out with the next steps.", 40),
    ("Contact", "contact.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Reach Out", 10),
    ("Contact", "contact.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "The movement starts with a conversation.", 20),
    ("Contact", "contact.hero.copy", "Hero copy", ContentBlock.LONG_TEXT, "Whether you need prayer, have questions about our ministries, or are ready to step into leadership, we want to hear from you.", 30),
]


PULSE_BLOG_MEMORY_DEFAULTS = {
    "welcome-september": {
        "label": "Welcome September",
        "intro": "A few simple memories from the month we are stepping into together.",
        "photos": [
            ("https://campus-pulse-lac.vercel.app/static/img/posters/welcome-september-2026.jpeg", "Welcome to September"),
            ("https://campus-pulse-lac.vercel.app/static/img/posters/freshers-picnic-2026.jpg", "Freshers picnic invitation"),
            ("https://campus-pulse-lac.vercel.app/static/img/posters/dance-class-2026.jpeg", "Dance class opening"),
        ],
        "videos": [
            ("September welcome recap", "", "https://campus-pulse-lac.vercel.app/static/img/posters/welcome-september-2026.jpeg"),
            ("Family moments", "", "https://campus-pulse-lac.vercel.app/static/img/stitch/campus-pulse-home-2.png"),
        ],
    },
    "mission-week-story": {
        "label": "Mission Week",
        "intro": "These memories help the story feel real, not just announced.",
        "photos": [
            ("https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-3.png", "Campus outreach"),

            ("https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-4.png", "Prayer and fellowship"),
            ("https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-5.png", "Serving together"),
        ],
        "videos": [
            ("Mission Week highlights", "", "https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-3.png"),
            ("Prayer walk moments", "", "https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-4.png"),
        ],
    },
    "ministry-stories": {
        "label": "Ministry stories",
        "intro": "A look at the people, teams, and quiet work behind the ministry.",
        "photos": [
            ("https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-1.png", "Serving through movement"),
            ("https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-2.png", "Prayer before ministry"),
            ("https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-3.png", "Media and storytelling"),
        ],
        "videos": [
            ("Ministry team moments", "", "https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-1.png"),
            ("Behind the service", "", "https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-2.png"),
        ],
    },
}

memory_order = 260
for slug, defaults in PULSE_BLOG_MEMORY_DEFAULTS.items():
    label = defaults["label"]
    PAGE_CONTENT_DEFINITIONS.append(
        ("Pulse Page", f"pulse.blog.{slug}.memory_intro", f"{label} memory intro", ContentBlock.LONG_TEXT, defaults["intro"], memory_order)
    )
    memory_order += 10
    for index, (image, caption) in enumerate(defaults["photos"], start=1):
        PAGE_CONTENT_DEFINITIONS.extend(
            [
                ("Pulse Page", f"pulse.blog.{slug}.memory_photo_{index}.image", f"{label} memory photo {index} URL", ContentBlock.URL, image, memory_order),
                ("Pulse Page", f"pulse.blog.{slug}.memory_photo_{index}.caption", f"{label} memory photo {index} caption", ContentBlock.SHORT_TEXT, caption, memory_order + 1),

            ]
        )
        memory_order += 10
    for index, (title, url, thumbnail) in enumerate(defaults["videos"], start=1):
        PAGE_CONTENT_DEFINITIONS.extend(
            [
                ("Pulse Page", f"pulse.blog.{slug}.memory_video_{index}.title", f"{label} memory video {index} title", ContentBlock.SHORT_TEXT, title, memory_order),
                ("Pulse Page", f"pulse.blog.{slug}.memory_video_{index}.url", f"{label} memory video {index} URL", ContentBlock.URL, url, memory_order + 1),
                ("Pulse Page", f"pulse.blog.{slug}.memory_video_{index}.thumbnail", f"{label} memory video {index} thumbnail URL", ContentBlock.URL, thumbnail, memory_order + 2),
            ]
        )
        memory_order += 10


def dashboard_sections():
    return [{"slug": slug, **config} for slug, config in SECTIONS.items() if config.get("show_in_sidebar", True)]


def admin_has_access(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


def dashboard_context(active="overview"):
    sections = {item["slug"]: item for item in dashboard_sections()}

    def section_items(slugs):
        return [sections[slug] for slug in slugs if slug in sections]

    nav_groups = [
        {
            "title": "Website content",
            "icon": "bi-window",
            "pages": PAGE_EDITORS,
            "items": section_items(["events", "ministries", "ministry-videos", "devotions", "pulse", "gallery", "leadership", "alumni"]),
            "active": active.startswith("page:") or active in {"events", "ministries", "ministry-videos", "devotions", "pulse", "gallery", "leadership", "alumni"},
        },
        {
            "title": "People & messages",
            "icon": "bi-people",
            "items": section_items(["members", "event-registrations", "contact-messages", "ministry-interests", "prayer-requests", "testimonies", "devotion-comments", "birthdays", "birthday-gifts"]),
            "active": active in {"members", "event-registrations", "contact-messages", "ministry-interests", "prayer-requests", "testimonies", "devotion-comments", "birthdays", "birthday-gifts"},
        },
        {
            "title": "Live & community",
            "icon": "bi-broadcast",
            "items": section_items(["live-meetings", "live-attendance", "live-prayer-points", "live-scriptures", "live-reminders", "live-chat", "live-audit"]),
            "active": active.startswith("live-"),
        },
        {
            "title": "Store & games",
            "icon": "bi-controller",
            "items": section_items(["merchandise", "merch-orders", "game-scores"]),
            "active": active in {"merchandise", "merch-orders", "game-scores"},
        },
        {
            "title": "Administration",
            "icon": "bi-gear",
            "items": section_items(["settings", "announcements", "access-requests", "sent-emails", "sent-whatsapp"]),
            "active": active in {"settings", "announcements", "access-requests", "sent-emails", "sent-whatsapp"},
        },
    ]
    return {
        "dashboard_sections": dashboard_sections(),
        "page_editors": PAGE_EDITORS,
        "active_section": active,
        "dashboard_nav_groups": nav_groups,
    }


def page_editor_config(slug):
    for item in PAGE_EDITORS:
        if item["slug"] == slug:
            return {**item, "public_url": reverse(item["public_url_name"])}
    raise Http404("Page editor not found.")



def ensure_page_content_blocks(page):
    """Create any missing editable fields for a dashboard page editor."""
    for block_page, key, label, content_type, value, order in PAGE_CONTENT_DEFINITIONS:
        if block_page != page:
            continue
        block, created = ContentBlock.objects.get_or_create(
            key=key,
            defaults={
                "page": block_page,
                "label": label,
                "content_type": content_type,
                "value": value,
                "display_order": order,
            },
        )
        if not created:
            updates = {}
            if block.page != block_page:
                updates["page"] = block_page
            if block.label != label:
                updates["label"] = label
            if block.content_type != content_type:
                updates["content_type"] = content_type
            if block.display_order != order:
                updates["display_order"] = order
            if updates:
                for field, field_value in updates.items():
                    setattr(block, field, field_value)
                block.save(update_fields=[*updates.keys(), "updated_at"])


def attention_item(title, description, queryset, section, icon, tone="gold"):
    """Build one card for the dashboard overview's Needs Attention panel."""

    try:
        count = queryset.count()
        latest = queryset.order_by("-created_at").first()
    except DatabaseError:
        count = 0
        latest = None
    return {
        "title": title,
        "description": description,
        "count": count,
        "latest": latest,
        "url": reverse("dashboard:section_list", kwargs={"section": section}),
        "icon": icon,
        "tone": tone,
    }


def safe_count(queryset):
    """Count dashboard records without breaking overview if a new table is pending migration."""
    try:
        return queryset.count()
    except DatabaseError:
        return 0


def section_config(slug):
    try:
        return SECTIONS[slug]
    except KeyError as exc:
        raise Http404("Dashboard section not found.") from exc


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


def object_visibility(obj):
    """Return dashboard visibility metadata for models that support hiding."""
    if not hasattr(obj, "is_active"):
        return {"can_toggle": False}
    visible = bool(obj.is_active)
    return {
        "can_toggle": True,
        "visible": visible,
        "label": "Hide" if visible else "Show",
        "css_class": "warning" if visible else "success",
    }


def object_approval(obj):
    """Return approval metadata for public request records."""
    approval_map = {
        JoinRequest: {"status": "approved", "label": "Approve"},
        MinistryInterest: {"status": "Approved", "label": "Approve"},
        EventRegistration: {"status": "approved", "label": "Approve"},
        MerchandiseOrder: {"status": "confirmed", "label": "Confirm Order"},
    }
    config = approval_map.get(type(obj))
    if not config or not hasattr(obj, "status"):
        return {"can_approve": False}

    current_status = (obj.status or "").strip().lower()

    target_status = config["status"].strip().lower()
    blocked_statuses = {"fulfilled", "cancelled", "inactive", "rejected"}
    is_approved = current_status in {target_status, "joined", "confirmed"}
    is_store_order = isinstance(obj, MerchandiseOrder)
    message_was_opened = bool(getattr(obj, "confirmation_sent_at", None))
    return {
        "can_approve": current_status not in blocked_statuses,
        "label": "Sent" if message_was_opened else "Send Confirmation" if is_store_order and is_approved else "Send Welcome" if is_approved else config["label"],
        "status": config["status"],
        "is_resend": is_approved,
        "is_store_order": is_store_order,
        "message_was_opened": message_was_opened,
    }


def object_game_award(obj):
    """Return dashboard reward action metadata for game score records."""
    if not isinstance(obj, GameScore):
        return {"can_award": False}
    is_awarded = obj.reward_status == "rewarded"
    is_disqualified = obj.reward_status == "disqualified"
    return {
        "can_award": not is_awarded and not is_disqualified,
        "label": "Awarded" if is_awarded else "Award Winner",
        "is_awarded": is_awarded,
    }


def object_live_meeting_action(obj):
    """Return host controls for Pulse Live meeting rows."""
    if not isinstance(obj, LiveMeeting):
        return {"show": False}
    return {
        "show": True,
        "can_go_live": obj.status in {"draft", "scheduled", "waiting"},

        "can_end_live": obj.status == "live",
        "can_join": obj.status in {"waiting", "live"},
        "public_url": f"{obj.get_absolute_url()}?host=1",
    }


def live_identity_session_key(meeting):
    return f"pulse_live_guest_{meeting.pk}"


def live_host_identity(user):
    return {
        "name": user.get_full_name() or user.get_username(),
        "email": getattr(user, "email", "") or user.get_username(),
        "role": "host",
        "host_session": True,
    }


def object_birthday_email(obj):
    """Return dashboard action metadata for birthday celebration emails."""
    if not isinstance(obj, BirthdayCelebrant):
        return {"can_send": False}
    current_year = timezone.localdate().year
    already_sent = obj.last_birthday_email_year == current_year
    return {
        "can_send": bool(obj.email and not already_sent),
        "already_sent": already_sent,
        "label": "Sent" if already_sent else "Send Birthday Email",
        "missing_email": not bool(obj.email),
    }


def object_birthday_gift_forward(obj):
    """Return dashboard links for forwarding reviewed birthday gifts to the celebrant."""

    if not isinstance(obj, BirthdayGift):
        return {"can_forward": False}
    celebrant = obj.celebrant
    if obj.status in {"cancelled", "delivered"}:
        return {"can_forward": False}
    return {
        "can_forward": bool(celebrant.email or celebrant.whatsapp_digits),
        "can_whatsapp": bool(celebrant.whatsapp_digits),
        "can_email": bool(celebrant.email),
        "whatsapp_ready": whatsapp_delivery_ready(),
        "email_ready": email_delivery_ready(),
        "missing_contact": not bool(celebrant.email or celebrant.whatsapp_digits),
    }


def object_birthday_gift_delivery(obj):
    """Return latest email/WhatsApp delivery attempts for a birthday gift."""
    if not isinstance(obj, BirthdayGift):
        return {"show": False}
    latest_email = EmailLog.objects.filter(
        related_model=obj.__class__.__name__,
        related_object_id=obj.pk,
    ).order_by("-created_at").first()
    latest_whatsapp = WhatsAppLog.objects.filter(
        related_model=obj.__class__.__name__,
        related_object_id=obj.pk,
    ).order_by("-created_at").first()

    return {
        "show": True,
        "email": latest_email.status if latest_email else "not_tried",
        "email_error": latest_email.error_message if latest_email else "",
        "whatsapp": latest_whatsapp.status if latest_whatsapp else "not_tried",
        "whatsapp_error": latest_whatsapp.error_message if latest_whatsapp else "",
    }



def dashboard_form(config):
    """Create the generated model form used by dashboard CRUD pages."""
    if config.get("model") is Announcement:
        return AnnouncementForm
    exclude = list(config.get("exclude", []))
    if config.get("model") is SiteSetting:
        exclude.extend(["created_at", "updated_at"])
    upload_fields = []
    if not settings.DASHBOARD_FILE_UPLOADS_ENABLED:
        upload_fields = [
            field.name
            for field in config["model"]._meta.fields
            if isinstance(field, (models.FileField, models.ImageField))
        ]
        exclude.extend(upload_fields)
    if config.get("fields"):
        fields = [field for field in config["fields"] if field not in upload_fields]
        return modelform_factory(config["model"], fields=fields)
    return modelform_factory(config["model"], fields="__all__", exclude=exclude or None)


def notify_new_public_content(section, obj, previous_status=None):
    """Alert opted-in members when an event or public live meeting is published."""
    if section == "devotions":
        if obj.status != "published" or previous_status == "published":
            return
        title = f"Morning devotion: {obj.title}"
        body = obj.scripture_reference
        path = reverse("core:devotional_detail", kwargs={"slug": obj.slug})
    elif section == "events":
        publishable = {"upcoming", "registration_open", "ongoing"}
        if obj.status not in publishable or previous_status in publishable:
            return
        title = f"New Campus Pulse event: {obj.title}"
        body = f"{obj.date:%a, %d %b} · {obj.start_time:%H:%M} · {obj.venue}"
        path = reverse("events:detail", kwargs={"slug": obj.slug})
    elif section == "live-meetings":
        publishable = {"scheduled", "waiting", "live"}
        if obj.status not in publishable or obj.visibility not in {"public", "members"}:
            return
        if previous_status in publishable and previous_status == obj.status:
            return
        label = "Live now" if obj.status == "live" else "Upcoming live meeting"
        title = f"{label}: {obj.title}"
        body = obj.short_description or "Open Campus Pulse to see the meeting details."
        path = reverse("pulse_live:room", kwargs={"slug": obj.slug})
    else:
        return
    send_push_to_all_members(title, body, path)


def style_form(form):
    """Apply Bootstrap-friendly classes to generated dashboard forms."""
    for field in form.fields.values():
        widget = field.widget
        if isinstance(field, forms.DateTimeField):
            field.input_formats = ["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"]
            widget.input_type = "datetime-local"
            widget.format = "%Y-%m-%dT%H:%M"
            widget.attrs.setdefault("step", "60")
        elif isinstance(field, forms.DateField):
            field.input_formats = ["%Y-%m-%d"]
            widget.input_type = "date"
            widget.format = "%Y-%m-%d"
        elif isinstance(field, forms.TimeField):

            field.input_formats = ["%H:%M", "%H:%M:%S"]
            widget.input_type = "time"
            widget.format = "%H:%M"
            widget.attrs.setdefault("step", "60")
        input_type = getattr(widget, "input_type", "")
        css_class = "form-check-input" if input_type == "checkbox" else "form-control"
        existing = widget.attrs.get("class", "")
        widget.attrs["class"] = f"{existing} {css_class}".strip()
    return form


def birthday_leader_autofill_data(section):
    """Return leader profile data used to auto-fill birthday celebrant forms."""
    if section != "birthdays":
        return {}
    return {
        str(leader.pk): {
            "full_name": leader.name,
            "email": leader.email,
            "photo_url": leader.photo_src,
            "ministry_role": leader.get_role_display(),
            "gift_phone": leader.whatsapp or leader.phone,
        }
        for leader in Leader.objects.filter(current=True).order_by("display_order", "name")
    }


def section_form_context(request, section, config, form, mode, obj=None):
    media_field_names = {
        field_name
        for field_name, field in form.fields.items()
        if getattr(field.widget, "input_type", "") == "url"
        and any(term in field_name.lower() for term in ("image", "photo", "poster", "banner", "video", "thumbnail", "logo", "favicon"))
    }
    context = {

        **dashboard_context(section),
        "section": {"slug": section, **config},
        "form": form,
        "mode": mode,
        "birthday_leader_autofill": birthday_leader_autofill_data(section),
        "media_field_names": media_field_names,
        "media_upload_token": _media_upload_token(request.user),
    }
    if obj is not None:
        context["object"] = obj
    return context


class DashboardLoginView(LoginView):
    template_name = "dashboard/login.html"

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["username"].widget.attrs.update(
            {
                "placeholder": "admin@campuspulse.org",
                "autocomplete": "username",
                "inputmode": "email",
            }
        )
        form.fields["password"].widget.attrs.update(
            {
                "placeholder": "Enter your password",
                "autocomplete": "current-password",
            }
        )
        return form


class DashboardLogoutView(LogoutView):

    pass


@login_required
@require_http_methods(["GET", "POST"])
def apply_pending_migrations(request):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    if request.method == "GET":
        return render(request, "dashboard/maintenance_migrations.html")
    try:
        call_command("migrate", interactive=False, verbosity=0)
    except Exception:
        messages.error(request, "Database updates could not be applied. Check the deployment logs and database connection.")
    else:
        messages.success(request, "Database updates applied successfully.")
    return redirect("dashboard:overview")


@require_http_methods(["GET", "POST"])
def signup(request):
    form = AdminAccessRequestForm(request.POST or None)
    success = False
    if form.is_valid():
        form.save()
        success = True
        form = AdminAccessRequestForm()
    return render(request, "dashboard/signup.html", {"form": form, "success": success})


@login_required
def overview(request):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)


    confirmed_income = (
        TreasuryTransaction.objects.filter(transaction_type="income", status__in=["confirmed", "reconciled"])
        .aggregate(total=models.Sum("amount"))["total"]
        or 0
    )
    confirmed_expenses = (
        TreasuryTransaction.objects.filter(transaction_type="expense", status__in=["confirmed", "reconciled"])
        .aggregate(total=models.Sum("amount"))["total"]
        or 0
    )
    approved_budgets = (
        TreasuryBudget.objects.filter(status__in=["approved", "closed"]).aggregate(total=models.Sum("approved_amount"))["total"]
        or 0
    )
    approved_store_batches = StoreLedger.objects.filter(status__in=["selling", "closed"])
    approved_store_received = approved_store_batches.aggregate(total=models.Sum("amount_received"))["total"] or 0
    approved_store_items = approved_store_batches.aggregate(total=models.Sum("quantity_sold"))["total"] or 0
    confirmed_merch_orders = MerchandiseOrder.objects.filter(status__in=["confirmed", "fulfilled"])
    confirmed_merch_quantity = confirmed_merch_orders.aggregate(total=models.Sum("quantity"))["total"] or 0

    # Broad counts for the dashboard stat cards.
    stats = {
        "members": JoinRequest.objects.count(),
        "upcoming_events": Event.objects.filter(status__in=["upcoming", "registration_open"]).count(),
        "prayer_requests": PrayerRequest.objects.exclude(status="closed").count(),
        "devotions": Devotional.objects.filter(status="published").count(),

    }
    treasury_summary = {
        "approved_budgets": approved_budgets,
        "confirmed_income": confirmed_income,
        "confirmed_expenses": confirmed_expenses,
        "balance": confirmed_income - confirmed_expenses,
        "store_received": approved_store_received,
        "approved_store_items": approved_store_items + confirmed_merch_quantity,
        "confirmed_merch_orders": confirmed_merch_orders.count(),
    }

    # Actionable submissions that should be visible immediately after login.
    # Add new items here when new public forms or approval workflows are introduced.
    attention_alerts = [
        attention_item(
            "New event registrations",
            "People have registered interest for events and need review.",
            EventRegistration.objects.all(),
            "event-registrations",
            "bi-ticket-perforated",
            "gold",
        ),
        attention_item(
            "New member requests",
            "Students are asking to join the Campus Pulse family.",
            JoinRequest.objects.filter(status="new"),
            "members",
            "bi-person-plus",
            "blue",
        ),
        attention_item(
            "Unread contact messages",
            "Messages from the public contact form are waiting.",
            ContactMessage.objects.filter(handled=False),
            "contact-messages",

            "bi-envelope",
            "gold",
        ),
        attention_item(
            "Pending admin access",
            "Stewards requested dashboard access approval.",
            AdminAccessRequest.objects.filter(status="pending"),
            "access-requests",
            "bi-shield-lock",
            "red",
        ),
        attention_item(
            "Prayer follow-up",
            "New or follow-up prayer requests need pastoral attention.",
            PrayerRequest.objects.filter(status__in=["new", "follow_up"]),
            "prayer-requests",
            "bi-heart-pulse",
            "blue",
        ),
        attention_item(
            "Ministry interests",
            "Students submitted ministry interest forms.",
            MinistryInterest.objects.filter(status__iexact="new"),
            "ministry-interests",
            "bi-diagram-3",
            "gold",
        ),
        attention_item(
            "Testimonies to approve",
            "New testimonies need review before going public.",
            Testimony.objects.filter(approved=False),
            "testimonies",
            "bi-chat-quote",
            "red",
        ),

        attention_item(
            "Devotion comments to review",
            "Approve comments before they appear on devotion pages.",
            DevotionalComment.objects.filter(status="pending"),
            "devotion-comments",
            "bi-chat-heart",
            "blue",
        ),
        attention_item(
            "New store bookings",
            "Students booked shirts, jumpers, or other Campus Pulse merch.",
            MerchandiseOrder.objects.filter(status="new"),
            "merch-orders",
            "bi-bag-heart",
            "gold",
        ),
        attention_item(
            "Birthday gifts to coordinate",
            "People sent birthday messages or rewards for Campus Pulse members.",
            BirthdayGift.objects.filter(status="new"),
            "birthday-gifts",
            "bi-gift",
            "gold",
        ),
        attention_item(
            "Game winners to review",
            "Students played web games and may qualify for rewards.",
            GameScore.objects.filter(reward_status="pending"),
            "game-scores",
            "bi-controller",
            "blue",
        ),
        attention_item(
            "Pulse Live rooms active",
            "A live or waiting online gathering needs host attention.",

            LiveMeeting.objects.filter(status__in=["waiting", "live"]),
            "live-meetings",
            "bi-broadcast-pin",
            "red",
        ),
    ]
    attention_alerts = [alert for alert in attention_alerts if alert["count"] > 0]
    return render(
        request,
        "dashboard/overview.html",
        {
            **dashboard_context("overview"),
            "stats": stats,
            "overview_stats": [
                {"label": "Members", "value": stats["members"], "icon": "bi-people", "url": reverse("dashboard:section_list", args=["members"])},
                {"label": "Upcoming events", "value": stats["upcoming_events"], "icon": "bi-calendar-event", "url": reverse("dashboard:section_list", args=["events"])},
                {"label": "Published devotions", "value": stats["devotions"], "icon": "bi-book-half", "url": reverse("dashboard:section_list", args=["devotions"])},
                {"label": "Prayer follow-up", "value": stats["prayer_requests"], "icon": "bi-heart-pulse", "url": reverse("dashboard:section_list", args=["prayer-requests"])},
            ],
            "treasury_summary": treasury_summary,
            "attention_alerts": attention_alerts,
            "upcoming_events": Event.objects.order_by("date")[:5],
            "recent_prayers": PrayerRequest.objects.all()[:5],
            "recent_members": JoinRequest.objects.all()[:5],
            "recent_messages": ContactMessage.objects.all()[:5],
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def page_editor(request, page):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    config = page_editor_config(page)
    ensure_page_content_blocks(config["page"])
    allowed_keys = {
        key
        for block_page, key, _label, _content_type, _value, _order in PAGE_CONTENT_DEFINITIONS
        if block_page == config["page"]

    }
    blocks = list(ContentBlock.objects.filter(page=config["page"], key__in=allowed_keys).order_by("display_order", "label"))
    if request.method == "POST":
        changed = 0
        for block in blocks:
            field_name = f"block_{block.pk}"
            new_value = request.POST.get(field_name, "")
            if block.value != new_value:
                block.value = new_value
                block.save(update_fields=["value", "updated_at"])
                changed += 1
        messages.success(request, f"{config['title']} saved. {changed} item{'s' if changed != 1 else ''} updated.")
        return redirect("dashboard:page_editor", page=page)

    return render(
        request,
        "dashboard/page_editor.html",
        {
            **dashboard_context(f"page:{page}"),
            "page_config": config,
            "blocks": blocks,
            "helper_links": PAGE_EDITOR_HELPERS.get(page, []),
            "media_upload_token": _media_upload_token(request.user),
        },
    )


def _media_upload_token(user):
    """Issue a short-lived capability for the separate Vercel Blob upload route."""
    secret = getattr(settings, "MEDIA_UPLOAD_SIGNING_KEY", "")
    if not secret or not user.is_authenticated or not admin_has_access(user):
        return ""
    expires = int(timezone.now().timestamp()) + 900
    payload = f"{user.pk}:{expires}"
    signature = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()

    return f"{user.pk}.{expires}.{signature}"


@login_required
def section_list(request, section):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    model = config["model"]

    if config.get("singleton"):
        obj, _ = model.objects.get_or_create()
        return redirect("dashboard:section_edit", section=section, pk=obj.pk)

    try:
        queryset = model.objects.all()
        if section == "devotions":
            queryset = queryset.annotate(
                like_count=Count("reactions", distinct=True),
                comment_count=Count("comments", distinct=True),
            )
        objects = list(queryset.order_by(*config.get("ordering", ["-pk"])))
    except DatabaseError:
        messages.error(request, "This dashboard section is waiting for its database table. Run migrations, then refresh.")
        objects = []
    fields = config["list_fields"]
    rows = []
    for obj in objects:
        rows.append(
            {
                "object": obj,
                "values": [display_value(obj, field) for field in fields],
                "visibility": object_visibility(obj),
                "approval": object_approval(obj),
                "game_award": object_game_award(obj),

                "live_meeting": object_live_meeting_action(obj),
                "birthday_email": object_birthday_email(obj),
                "birthday_gift_forward": object_birthday_gift_forward(obj),
                "birthday_gift_delivery": object_birthday_gift_delivery(obj),
            }
        )
    return render(
        request,
        "dashboard/section_list.html",
        {
            **dashboard_context(section),
            "section": {"slug": section, **config},
            "fields": fields,
            "rows": rows,
        },
    )


@login_required
@require_http_methods(["POST"])
def announcement_publish(request, pk):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    announcement = get_object_or_404(Announcement, pk=pk)
    if announcement.is_published:
        messages.info(request, "This announcement has already been published.")
        return redirect("dashboard:section_list", section="announcements")

    if announcement.audience == "individual":
        member = announcement.recipient
        if not member or not member.email:
            messages.error(request, "Choose a registered person with an email address before publishing.")
            return redirect("dashboard:section_edit", section="announcements", pk=announcement.pk)
        recipients = [(member.email.strip(), member.full_name or "Campus Pulse family")]
        push_member_ids = [member.pk]
    else:
        members = JoinRequest.objects.filter(
            status__in=("new", "contacted", "approved", "joined"),
        ).exclude(email="").order_by("-created_at")
        distinct_recipients = {}
        for member in members:
            address = member.email.strip()
            distinct_recipients.setdefault(address.lower(), (address, member.full_name or "Campus Pulse family"))
        recipients = list(distinct_recipients.values())
        push_member_ids = list(members.values_list("pk", flat=True))

    now = timezone.now()
    sent_count = 0
    failed_count = 0
    email_ready = email_delivery_ready()
    from_email = settings.DEFAULT_FROM_EMAIL
    if email_ready:
        app_link = request.build_absolute_uri(reverse("core:app_announcements"))
        for address, name in recipients:
            body = f"Hello {name},\n\n{announcement.message.strip()}\n\nRead this announcement in Campus Pulse: {app_link}\n\nPotter's Time"
            error_message = ""
            try:
                delivered = send_mail(announcement.title, body, from_email, [address], fail_silently=False)
                if delivered:
                    sent_count += 1
                    status = SENT
                else:
                    failed_count += 1
                    status = "failed"
                    error_message = "Email backend returned 0."
            except Exception as exc:
                failed_count += 1
                status = "failed"
                error_message = str(exc)
            EmailLog.objects.create(
                recipient=address,
                subject=announcement.title,
                body=body,
                status=status,
                from_email=from_email,
                related_model="Announcement",
                related_object_id=announcement.pk,
                related_object_label=str(announcement),
                error_message=error_message,
                sent_at=now if status == SENT else None,
                sent_by=request.user,
            )
    else:
        failed_count = len(recipients)

    app_link = request.build_absolute_uri(reverse("core:app_announcements"))
    push_configured, push_sent_count, push_failed_count = send_push_to_members(
        push_member_ids,
        announcement.title,
        announcement.message.strip(),
        app_link,
    )

    announcement.is_published = True
    announcement.published_at = now
    announcement.recipient_count = len(recipients)
    announcement.email_sent_count = sent_count
    announcement.email_failed_count = failed_count
    announcement.push_sent_count = push_sent_count
    announcement.push_failed_count = push_failed_count
    announcement.save(update_fields=[
        "is_published", "published_at", "recipient_count", "email_sent_count", "email_failed_count",
        "push_sent_count", "push_failed_count", "updated_at",
    ])

    if not email_ready:
        messages.warning(request, "Announcement published in the app. Email delivery is not configured, so no emails were sent.")
    elif failed_count:
        messages.warning(request, f"Announcement published in the app. Email sent to {sent_count}; {failed_count} failed.")
    else:
        messages.success(request, f"Announcement published and sent to {sent_count} registered email address(es).")
    if not push_configured:
        messages.warning(request, "Push delivery is not configured yet. Add the Firebase settings to Vercel to send device alerts.")
    elif push_failed_count:
        messages.warning(request, f"Push sent to {push_sent_count} device(s); {push_failed_count} failed. Check Firebase and device registration.")
    elif not push_sent_count:
        messages.info(request, "No opted-in devices are registered for push alerts yet.")
    else:
        messages.success(request, f"Push alert sent to {push_sent_count} device(s).")
    return redirect("dashboard:section_list", section="announcements")


@login_required
@require_http_methods(["POST"])
def announcement_test_push(request):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    app_link = request.build_absolute_uri(reverse("core:app_announcements"))
    push_configured, sent_count, failed_count = send_push_to_all_members(
        "Campus Pulse test notification",
        "This is a test of Campus Pulse notifications. No action is needed.",
        app_link,
    )
    if not push_configured:
        messages.error(request, "Push delivery is not configured. " + firebase_push_setup_issue())
    elif failed_count:
        messages.warning(request, f"Test push sent to {sent_count} device(s); {failed_count} failed.")
    elif sent_count:
        messages.success(request, f"Test push sent to {sent_count} opted-in device(s).")
    else:
        messages.info(request, "No opted-in devices are registered for push alerts yet.")
    return redirect("dashboard:section_list", section="announcements")


@login_required
@require_http_methods(["POST"])
def devotion_schedule_next(request):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    target_date = timezone.localdate()
    scheduled_for = timezone.make_aware(
        datetime.combine(target_date, time(hour=7)),
        timezone.get_current_timezone(),
    )
    if scheduled_for <= timezone.now():
        target_date += timedelta(days=1)
        scheduled_for = timezone.make_aware(
            datetime.combine(target_date, time(hour=7)),
            timezone.get_current_timezone(),
        )

    try:
        result = generate_daily_devotion(today=target_date, scheduled_for=scheduled_for)
    except RuntimeError as exc:
        logger.exception("Could not generate an AI devotion from the dashboard")
        messages.error(request, f"AI devotion generation failed: {exc}. No devotion was saved.")
        return redirect("dashboard:section_list", section="devotions")

    if result.get("created"):
        messages.success(
            request,
            f"AI devotion scheduled for {scheduled_for:%A, %B %d at %I:%M %p} East Africa time.",
        )
    elif result.get("reason") == "already_exists":
        messages.info(request, "A devotion is already scheduled or published for that date.")
    elif result.get("reason") == "openai_not_configured":
        messages.error(request, "AI devotion generation is not configured. Add OPENAI_API_KEY to the Vercel Production environment.")
    else:
        messages.error(request, "The AI devotion could not be scheduled.")
    return redirect("dashboard:section_list", section="devotions")


@login_required
@require_http_methods(["POST"])
def section_toggle_visibility(request, section, pk):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    obj = get_object_or_404(config["model"], pk=pk)
    if not hasattr(obj, "is_active"):
        messages.error(request, "This item does not support hiding.")
        return redirect("dashboard:section_list", section=section)

    obj.is_active = not obj.is_active
    obj.save(update_fields=["is_active"])
    state = "shown on" if obj.is_active else "hidden from"
    messages.success(request, f"{obj} is now {state} the public site.")
    return redirect("dashboard:section_list", section=section)



@login_required
@require_http_methods(["POST"])
def game_score_award(request, pk):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    score = get_object_or_404(GameScore, pk=pk)
    if score.reward_status == "disqualified":
        messages.error(request, "This score is disqualified and cannot be awarded.")
    elif score.reward_status == "rewarded":
        messages.info(request, f"{score.player_name} is already marked as awarded.")
    else:
        score.reward_status = "rewarded"
        score.notes = (score.notes or "").strip()
        note = f"Awarded by {request.user.get_username()} on {timezone.localdate()}."
        score.notes = f"{score.notes}\n{note}".strip() if score.notes else note
        score.save(update_fields=["reward_status", "notes", "updated_at"])
        messages.success(request, f"{score.player_name} has been awarded as a game winner.")

    return redirect("dashboard:section_list", section="game-scores")


@login_required
@require_http_methods(["POST"])
def live_meeting_go_live(request, pk):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    meeting = get_object_or_404(LiveMeeting, pk=pk)
    now = timezone.now()
    if meeting.status == "ended":
        messages.error(request, "This Pulse Live meeting has already ended. Create or schedule a new meeting instead.")
        return redirect("dashboard:section_list", section="live-meetings")
    if meeting.end_datetime <= now:

        meeting.end_datetime = now + timedelta(hours=1)
    if meeting.start_datetime > now:
        meeting.start_datetime = now
    try:
        get_live_provider().create_room(meeting)
    except LiveProviderError as exc:
        messages.error(request, f"Pulse Live media room was not created: {exc}")
        return redirect("dashboard:section_list", section="live-meetings")
    meeting.status = "live"
    meeting.save(update_fields=["status", "start_datetime", "end_datetime", "visibility", "requires_authentication", "updated_at"])
    request.session[live_identity_session_key(meeting)] = live_host_identity(request.user)
    request.session.modified = True
    LiveMeetingAuditLog.objects.create(meeting=meeting, actor=request.user, action="started", details="Started from dashboard Go Live button.")
    messages.success(request, f"{meeting.title} is live now. The Pulse Live page will show We're Live.")
    return redirect(meeting.get_absolute_url())


@login_required
@require_http_methods(["POST"])
def live_meeting_end_live(request, pk):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    meeting = get_object_or_404(LiveMeeting, pk=pk)
    meeting.status = "ended"
    meeting.end_datetime = timezone.now()
    meeting.save(update_fields=["status", "end_datetime", "visibility", "requires_authentication", "updated_at"])
    LiveMeetingAuditLog.objects.create(meeting=meeting, actor=request.user, action="ended", details="Ended from dashboard End Live button.")
    messages.success(request, f"{meeting.title} has ended and moved to Pulse Live history.")
    return redirect("dashboard:section_list", section="live-meetings")


@login_required
@require_http_methods(["POST"])
def birthday_email_send(request, pk):

    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    celebrant = get_object_or_404(BirthdayCelebrant, pk=pk)
    result = send_birthday_email(celebrant, force=True)
    if result["status"] == "sent":
        messages.success(request, f"Birthday email sent to {celebrant.full_name}. It is now recorded in Sent Emails.")
    elif result["status"] == "already_sent":
        messages.info(request, f"The birthday email for {celebrant.full_name} was already sent this year.")
    else:
        messages.error(request, f"Birthday email was not sent for {celebrant.full_name}: {result['error']}")
    return redirect("dashboard:section_list", section="birthdays")


@login_required
@require_http_methods(["POST"])
def birthday_gift_send_whatsapp(request, pk):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    gift = get_object_or_404(BirthdayGift, pk=pk)
    if not gift.celebrant.whatsapp_digits:
        messages.error(request, f"{gift.celebrant.full_name} has no birthday WhatsApp number saved.")
        return redirect("dashboard:section_list", section="birthday-gifts")

    result = send_whatsapp_message(
        gift.celebrant.whatsapp_digits,
        birthday_gift_message(gift),
        related_obj=gift,
        sent_by=request.user,
        recipient_name=gift.celebrant.full_name,
    )
    if result == WHATSAPP_SENT:
        gift.status = "contacted"
        gift.save(update_fields=["status", "updated_at"])

        messages.success(request, f"WhatsApp message sent from the Campus Pulse WhatsApp Business number to {gift.celebrant.full_name}.")
    elif result == WHATSAPP_NOT_CONFIGURED:
        messages.error(request, "WhatsApp Business API is not configured yet. Add the WhatsApp env vars in Vercel first.")
    else:
        messages.error(request, "WhatsApp message failed. Open Sent WhatsApp to see the failure reason.")
    return redirect("dashboard:section_list", section="birthday-gifts")


@login_required
@require_http_methods(["POST"])
def birthday_gift_send_email(request, pk):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    gift = get_object_or_404(BirthdayGift, pk=pk)
    recipient = gift.celebrant.email
    subject = f"Birthday message for {gift.celebrant.full_name}"
    body = birthday_gift_message(gift)
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "") or getattr(settings, "EMAIL_HOST_USER", "")

    if not recipient:
        messages.error(request, f"{gift.celebrant.full_name} has no birthday email address saved.")
        return redirect("dashboard:section_list", section="birthday-gifts")
    if not email_delivery_ready():
        EmailLog.objects.create(
            recipient=recipient,
            subject=subject,
            body=body,
            status="failed",
            from_email=from_email,
            related_model=gift.__class__.__name__,
            related_object_id=gift.pk,
            related_object_label=str(gift),
            error_message="SMTP email settings are not configured in Vercel production.",
            sent_by=request.user,

        )
        messages.error(request, "Email sending is not configured yet. Open Sent Emails to see the failure record.")
        return redirect("dashboard:section_list", section="birthday-gifts")

    try:
        sent_count = send_mail(subject, body, from_email, [recipient], fail_silently=False)
    except Exception as exc:
        EmailLog.objects.create(
            recipient=recipient,
            subject=subject,
            body=body,
            status="failed",
            from_email=from_email,
            related_model=gift.__class__.__name__,
            related_object_id=gift.pk,
            related_object_label=str(gift),
            error_message=str(exc),
            sent_by=request.user,
        )
        messages.error(request, "Birthday email failed. Open Sent Emails to see the failure reason.")
        return redirect("dashboard:section_list", section="birthday-gifts")

    if sent_count:
        EmailLog.objects.create(
            recipient=recipient,
            subject=subject,
            body=body,
            status=SENT,
            from_email=from_email,
            related_model=gift.__class__.__name__,
            related_object_id=gift.pk,
            related_object_label=str(gift),
            sent_at=timezone.now(),
            sent_by=request.user,
        )

        gift.status = "contacted"
        gift.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Birthday email sent from the Campus Pulse email to {gift.celebrant.full_name}.")
    else:
        messages.error(request, "Birthday email was not sent. The email backend returned 0.")
    return redirect("dashboard:section_list", section="birthday-gifts")


@login_required
@require_http_methods(["GET", "POST"])
def section_approve(request, section, pk):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    obj = get_object_or_404(config["model"], pk=pk)
    approval = object_approval(obj)
    if not approval.get("can_approve"):
        messages.error(request, "This record cannot be approved from the list.")
        return redirect("dashboard:section_list", section=section)

    default_subject, default_body = approval_email_preview(obj)
    recipient = getattr(obj, "email", "") or getattr(obj, "institutional_email", "")

    if request.method == "GET":
        return render(
            request,
            "dashboard/approval_preview.html",
            {
                **dashboard_context(section),
                "section": {"slug": section, **config},
                "object": obj,
                "approval": approval,
                "recipient": recipient,
                "subject": default_subject,
                "body": default_body,

                "official_email": OFFICIAL_MINISTRY_EMAIL,
                "email_delivery_ready": email_delivery_ready(),
            },
        )

    subject_text = request.POST.get("subject", default_subject).strip() or default_subject
    body_text = request.POST.get("body", default_body).strip() or default_body
    update_fields = []

    if (obj.status or "").strip().lower() != approval["status"].strip().lower():
        obj.status = approval["status"]
        update_fields.append("status")

    if update_fields:
        obj.save(update_fields=update_fields)

    merch_transaction = None
    if approval.get("is_store_order"):
        merch_transaction = record_merch_order_income(obj, request.user)

    if email_delivery_ready() and recipient:
        result = send_approval_confirmation(
            obj,
            subject=subject_text,
            body=body_text,
            force=True,
            sent_by=request.user,
        )
        if result == SENT:
            action_text = "order confirmation" if approval.get("is_store_order") else "welcome"
            money_note = " Money was recorded in treasury." if merch_transaction else ""
            messages.success(request, f"{obj} approved. The {action_text} email was sent from the Campus Pulse email.{money_note}")
            return redirect("dashboard:section_list", section=section)
        messages.error(
            request,

            f"{obj} was approved, but the email was not delivered. Open Sent Emails to see the failure reason.",
        )
        return redirect("dashboard:section_list", section=section)

    if recipient:
        action_text = "order confirmation" if approval.get("is_store_order") else "welcome"
        money_note = " Money was recorded in treasury." if merch_transaction else ""
        EmailLog.objects.create(
            recipient=recipient,
            subject=subject_text,
            body=body_text,
            status="failed",
            from_email=getattr(settings, "DEFAULT_FROM_EMAIL", OFFICIAL_MINISTRY_EMAIL),
            related_model=obj.__class__.__name__,
            related_object_id=getattr(obj, "pk", None),
            related_object_label=str(obj),
            error_message="SMTP email settings are not configured in Vercel production.",
            sent_by=request.user,
        )
        messages.warning(
            request,
            f"{obj} approved, but automatic email sending is not configured. A {action_text} draft can be opened, but it must be sent manually.{money_note}",
        )
    else:
        messages.success(request, f"{obj} approved.")
        messages.warning(request, "This record has no email address, so no welcome draft could be opened.")
    return redirect("dashboard:section_list", section=section)


@login_required
@require_http_methods(["GET", "POST"])
def section_create(request, section):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)

    if config.get("disable_create"):
        return redirect("dashboard:section_list", section=section)
    if config.get("singleton"):
        obj, _ = config["model"].objects.get_or_create()
        return redirect("dashboard:section_edit", section=section, pk=obj.pk)

    Form = dashboard_form(config)
    form = style_form(Form(request.POST or None, request.FILES or None))
    if form.is_valid():
        try:
            obj = form.save(commit=False)
            if hasattr(obj, "created_by") and not obj.created_by_id:
                obj.created_by = request.user
            if hasattr(obj, "slug") and not obj.slug:
                obj.slug = slugify(getattr(obj, "title", str(obj)))[:50]
            obj.save()
            form.save_m2m()
            notify_new_public_content(section, obj)
        except DatabaseError:
            messages.error(request, "This record could not be saved because the database is not ready for this section. Please refresh and try again.")
            return render(
                request,
                "dashboard/section_form.html",
                section_form_context(request, section, config, form, "Create"),
            )
        return redirect("dashboard:section_list", section=section)

    return render(
        request,
        "dashboard/section_form.html",
        section_form_context(request, section, config, form, "Create"),
    )


@login_required
@require_http_methods(["GET", "POST"])

def section_edit(request, section, pk):
    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    obj = get_object_or_404(config["model"], pk=pk)
    previous_status = getattr(obj, "status", None)
    Form = dashboard_form(config)
    form = style_form(Form(request.POST or None, request.FILES or None, instance=obj))
    if form.is_valid():
        try:
            edited = form.save(commit=False)
            if hasattr(edited, "created_by") and not edited.created_by_id:
                edited.created_by = request.user
            if hasattr(edited, "slug") and not edited.slug:
                edited.slug = slugify(getattr(edited, "title", str(edited)))[:50]
            edited.save()
            form.save_m2m()
            notify_new_public_content(section, edited, previous_status)
        except DatabaseError:
            messages.error(request, "This record could not be saved because the database is not ready for this section. Please refresh and try again.")
            return render(
                request,
                "dashboard/section_form.html",
                section_form_context(request, section, config, form, "Edit", obj),
            )
        return redirect("dashboard:section_list", section=section)

    return render(
        request,
        "dashboard/section_form.html",
        section_form_context(request, section, config, form, "Edit", obj),
    )


@login_required
@require_http_methods(["GET", "POST"])
def section_delete(request, section, pk):

    if not admin_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    if config.get("singleton"):
        return redirect("dashboard:section_list", section=section)
    obj = get_object_or_404(config["model"], pk=pk)
    if request.method == "POST":
        obj.delete()
        return redirect("dashboard:section_list", section=section)
    return render(
        request,
        "dashboard/confirm_delete.html",
        {
            **dashboard_context(section),
            "section": {"slug": section, **config},
            "object": obj,
        },
    )

