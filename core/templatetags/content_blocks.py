from django import template

from core.models import ContentBlock


register = template.Library()


@register.simple_tag
def content_block(key, default=""):
    """Return dashboard-managed content with a template fallback."""
    return ContentBlock.value_for(key, default)
