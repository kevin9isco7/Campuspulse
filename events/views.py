from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from gallery.models import GalleryItem

from .forms import EventRegistrationForm
from .models import Event


EVENT_GALLERY_CATEGORIES = {
    "bonfire": "bonfire",
    "festival": "colour_fest",
    "mission": "mission_week",
    "worship": "sunday_services",
    "fellowship": "fellowships",
    "service": "sunday_services",
    "outreach": "dance_outreach",
}


def event_list(request):
    upcoming = Event.objects.filter(
        status__in=["upcoming", "registration_open"],
        date__gte=timezone.localdate(),
    ).exclude(event_type="mission").order_by("date")
    past = Event.objects.filter(status__in=["completed", "cancelled"]).order_by("-date")[:8]
    hero_event = upcoming.filter(event_type="bonfire").first() or upcoming.first()
    return render(request, "events/list.html", {"upcoming": upcoming, "past": past, "hero_event": hero_event})


def event_video_cards(event, previous_event=None):
    """Collect up to three previous/current videos for event detail pages."""
    candidates = []
    if previous_event:
        candidates.extend(
            [
                {
                    "src": previous_event.previous_video_src,
                    "title": previous_event.previous_video_title or f"{previous_event.title} recap",
                    "label": "Previous Semester",
                    "thumbnail": previous_event.previous_video_thumbnail_url
                    or previous_event.poster_src
                    or previous_event.banner_image_src,
                },
                {
                    "src": previous_event.event_video_src,
                    "title": previous_event.event_video_title or f"{previous_event.title} moments",
                    "label": "Previous Semester",
                    "thumbnail": previous_event.event_video_thumbnail_url
                    or previous_event.poster_src
                    or previous_event.banner_image_src,
                },
            ]
        )
    candidates.extend(
        [
            {
                "src": event.previous_video_src,
                "title": event.previous_video_title or "Previous semester highlights",
                "label": "Previous Semester",
                "thumbnail": event.previous_video_thumbnail_url or event.poster_src or event.banner_image_src,
            },
            {
                "src": event.event_video_src,
                "title": event.event_video_title or f"{event.title} invitation",
                "label": "This Semester",
                "thumbnail": event.event_video_thumbnail_url or event.poster_src or event.banner_image_src,
            },
        ]
    )
    return [item for item in candidates if item["src"]][:3]


def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug)
    previous_event = (
        Event.objects.filter(event_type=event.event_type, status__in=["completed", "cancelled"], date__lt=event.date)
        .exclude(pk=event.pk)
        .order_by("-date")
        .first()
    )
    coming_next_event = (
        Event.objects.filter(event_type=event.event_type, status__in=["upcoming", "registration_open"], date__gt=event.date)
        .exclude(pk=event.pk)
        .order_by("date")
        .first()
    )
    gallery_category = EVENT_GALLERY_CATEGORIES.get(event.event_type, "other")
    gallery_filter = Q(category=gallery_category) | Q(event=event)
    if previous_event:
        gallery_filter |= Q(event=previous_event)
    event_gallery_items = GalleryItem.objects.filter(gallery_filter).exclude(photo_url="", photo="")[:6]
    registration_form = EventRegistrationForm(request.POST or None)
    if request.method == "POST" and registration_form.is_valid():
        registration = registration_form.save(commit=False)
        registration.event = event
        registration.save()
        messages.success(request, f"You are registered for {event.title}.")
        return redirect(event.get_absolute_url())
    if event.event_type == "bonfire":
        template = "events/bonfire.html"
    elif event.event_type == "mission":
        template = "events/mission_week.html"
    else:
        template = "events/detail.html"
    return render(
        request,
        template,
        {
            "event": event,
            "previous_event": previous_event,
            "coming_next_event": coming_next_event,
            "mission_gallery_items": event_gallery_items,
            "event_gallery_items": event_gallery_items,
            "event_videos": event_video_cards(event, previous_event),
            "registration_form": registration_form,
        },
    )
