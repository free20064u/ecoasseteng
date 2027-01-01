from django.contrib.sitemaps.views import sitemap
from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticViewSitemap(Sitemap):
    priority = 0.5
    changefreq = 'monthly'

    def items(self):
        return [
            'core:home',
            'core:about',
            'core:services',
            'core:industries',
            'core:why_ecoasset',
            'core:projects',
            'core:contact',
            'core:asset_integrity',
            'core:mechanical_electrical',
            'core:instrumentation_automation',
            'core:qhse_esg',
            'core:remediation',
            'core:procurement',
        ]

    def lastmod(self, obj):
        return None

    def location(self, obj):
        return reverse(obj)