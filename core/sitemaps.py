from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from django.utils import timezone

from devotions.models import Devotional
from events.models import Event
from ministries.models import Ministry


class CorePagesSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.7

    def items(self):
        return [
            "core:home",
            "core:about",
            "ministries:list",
            "events:list",
            "core:the_pulse",
            "core:devotions",
            "core:bible",
            "core:notes",
            "core:games",
            "core:gallery",
            "core:leadership",
            "core:alumni",
            "core:join",
            "core:contact",
        ]

    def location(self, item):
        return reverse(item)


class EventSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.7

    def items(self):
        return Event.objects.filter(
            status__in=["upcoming", "registration_open", "ongoing"],
            date__gte=timezone.localdate(),
        )

    def lastmod(self, item):
        return item.updated_at

    def location(self, item):
        return reverse("events:detail", kwargs={"slug": item.slug})


class MinistrySitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.6

    def items(self):
        return Ministry.objects.filter(is_active=True)

    def lastmod(self, item):
        return item.updated_at

    def location(self, item):
        return reverse("ministries:detail", kwargs={"pk": item.pk})


class DevotionSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.7

    def items(self):
        return Devotional.objects.filter(status="published")

    def lastmod(self, item):
        return item.updated_at

    def location(self, item):
        return reverse("core:devotional_detail", kwargs={"slug": item.slug})
