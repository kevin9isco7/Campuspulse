import re

from django import template


register = template.Library()


@register.filter
def tiktok_video_id(value):
    """Extract the numeric video id from a full TikTok video URL for embeds."""
    match = re.search(r"/video/(\d+)", value or "")
    return match.group(1) if match else ""
