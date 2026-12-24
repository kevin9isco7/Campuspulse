from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import MinistryInterestForm
from .models import Ministry


def ministry_list(request):
    """List active ministries and choose four image spotlight links for the bottom grid."""
    ministries = Ministry.objects.filter(is_active=True)
    ministry_list_items = list(ministries)
    featured_ministry = next(
        (ministry for ministry in ministry_list_items if "dance" in ministry.name.lower()),
        ministry_list_items[0] if ministry_list_items else None,
    )
    ministry_tiles = [ministry for ministry in ministry_list_items if ministry != featured_ministry]

    # Prefer the ministry types represented by the Stitch image row, then fill
    # any remaining slots with the next active ministries from the dashboard.
    spotlight_keywords = ["worship", "prayer", "media", "outreach"]
    spotlight_ministries = []
    for keyword in spotlight_keywords:
        match = next((ministry for ministry in ministry_list_items if keyword in ministry.name.lower()), None)
        if match and match not in spotlight_ministries:
            spotlight_ministries.append(match)
    for ministry in ministry_list_items:
        if len(spotlight_ministries) >= 4:
            break
        if ministry not in spotlight_ministries:
            spotlight_ministries.append(ministry)
    return render(
        request,
        "ministries/list.html",
        {
            "ministries": ministry_list_items,
            "featured_ministry": featured_ministry,
            "ministry_tiles": ministry_tiles,
            "spotlight_ministries": spotlight_ministries,
        },
    )


def ministry_detail(request, pk):
    """Show a ministry profile and save user interest directly to the dashboard."""
    ministry = get_object_or_404(Ministry, pk=pk, is_active=True)
    related_ministries = Ministry.objects.filter(is_active=True).exclude(pk=ministry.pk)[:3]
    form = MinistryInterestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        interest = form.save(commit=False)
        interest.ministry = ministry
        interest.save()
        messages.success(request, f"Your interest in {ministry.name} has been sent to the ministry team.")
        return redirect(ministry.get_absolute_url())
    return render(
        request,
        "ministries/detail.html",
        {"ministry": ministry, "related_ministries": related_ministries, "form": form},
    )
