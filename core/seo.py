from django.conf import settings
from django.http import HttpResponse


def robots_txt(request):
    content = "\n".join(
        [
            "User-agent: *",
            "Allow: /",
            "Disallow: /admin/",
            "Disallow: /dashboard/",
            "Disallow: /secretary/",
            "Disallow: /treasury/",
            "Disallow: /search/",
            f"Sitemap: {settings.PUBLIC_SITE_URL}/sitemap.xml",
            "",
        ]
    )
    return HttpResponse(content, content_type="text/plain; charset=utf-8")
