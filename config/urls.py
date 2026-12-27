from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from core.views import pwa_service_worker, robots_txt
from core.sitemaps import (
    CorePagesSitemap,
    DevotionSitemap,
    EventSitemap,
    MinistrySitemap,
    PulseBlogSitemap,
)

sitemaps = {
    "pages": CorePagesSitemap,
    "events": EventSitemap,
    "ministries": MinistrySitemap,
    "devotions": DevotionSitemap,
    "pulse": PulseBlogSitemap,
}

urlpatterns = [
    path("robots.txt", robots_txt, name="robots_txt"),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("service-worker.js", pwa_service_worker, name="pwa_service_worker"),
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("ministries/", include("ministries.urls")),
    path("events/", include("events.urls")),
    path("dashboard/", include("dashboard.urls")),
    path("treasury/", include("treasury.urls")),
    path("secretary/", include("secretary.urls")),
    path("live/", include("pulse_live.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler403 = "core.error_views.permission_denied"
handler404 = "core.error_views.page_not_found"
handler500 = "core.error_views.server_error"
