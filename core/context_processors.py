from .models import SiteSetting


def site_identity(request):
    return {"site_settings": SiteSetting.load()}
