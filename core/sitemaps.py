from django.contrib import sitemaps
from django.urls import reverse

from django.db.models import Q
from django.utils import timezone

from career.models import Article
from jobs.models import Job


class StaticViewSitemap(sitemaps.Sitemap):
    protocol = "https"

    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return ["core:home", "jobs:job_list", "notes:note_list", "exam_tests:test_home", "career:home", "career:sample_audit",
                "core:about", "core:contact", "core:privacy_policy", "core:terms"]

    def location(self, item):
        return reverse(item)


class ArticleSitemap(sitemaps.Sitemap):
    protocol = "https"
    def items(self):
        return Article.objects.filter(is_published=True)

    def location(self, article):
        return reverse("career:article_detail", args=[article.slug])

    def lastmod(self, article):
        return article.updated_at


class JobSitemap(sitemaps.Sitemap):
    protocol = "https"

    priority = 0.9
    changefreq = "daily"

    def items(self):

        return (
            Job.objects
            .filter(Q(last_date__isnull=True) | Q(last_date__gte=timezone.localdate()), is_active=True)
            .select_related("company")
            .order_by("-updated_at")
        )

    def location(self, obj):

        return reverse(
            "jobs:job_detail",
            kwargs={
                "job_id": obj.id
            }
        )

    def lastmod(self, obj):

        return obj.updated_at


sitemaps = {
    "static": StaticViewSitemap,
    "articles": ArticleSitemap,
    "jobs": JobSitemap,
}