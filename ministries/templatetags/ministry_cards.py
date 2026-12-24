from django import template


register = template.Library()


@register.filter
def card_image_index(value):
    try:
        number = int(value)
    except (TypeError, ValueError):
        number = 1
    return ((number - 1) % 6) + 1


@register.simple_tag
def ministry_card_image(value):
    return f"img/stitch/ministries-campus-pulse-{card_image_index(value)}.png"
