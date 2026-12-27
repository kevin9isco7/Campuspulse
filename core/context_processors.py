from django.conf import settings

from .models import SiteSetting


def site_identity(request):
    return {
        "site_settings": SiteSetting.load(),
        "public_site_url": settings.PUBLIC_SITE_URL,
    }
