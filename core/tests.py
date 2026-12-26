from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

@override_settings(ADSENSE_CLIENT_ID="ca-pub-1234567890123456")
class AdvertisingTests(SimpleTestCase):
    @override_settings(ADSENSE_ENABLED=True)
    def test_only_selected_workbook_requests_ads(self):
        for name in ("core:contact", "core:about", "core:privacy_policy", "core:terms", "career:sample_audit"):
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, 'name="google-adsense-account"')
                self.assertEqual(b"adsbygoogle.js" in response.content, name == "career:sample_audit")

    @override_settings(ADSENSE_ENABLED=False)
    def test_review_mode_verifies_without_serving(self):
        response = self.client.get(reverse("career:sample_audit"))
        self.assertContains(response, "ca-pub-1234567890123456")
        self.assertNotContains(response, "adsbygoogle.js")
        ads_txt = self.client.get(reverse("core:ads_txt"))
        self.assertEqual(ads_txt.content.strip(), b"google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0")



@override_settings(ADSENSE_CLIENT_ID="ca-pub-1234567890123456", ADSENSE_ENABLED=True)
class PublicReviewTests(TestCase):
    def test_public_content_and_verification(self):
        for url in ["/", "/career/", "/jobs/", "/notes/", "/tests/", "/accounts/login/"]:
            with self.subTest(url=url):
                page = self.client.get(url, secure=True)
                self.assertContains(page, 'name="google-adsense-account" content="ca-pub-1234567890123456"', count=1)
                self.assertNotContains(page, "adsbygoogle.js")
        self.assertRedirects(self.client.get("/mentorship/"), "/career/")
        self.assertContains(self.client.get("/"), reverse("career:sample_audit"))
        self.assertContains(self.client.get("/career/"), reverse("career:sample_audit"))

    def test_discovery_files(self):
        sitemap = self.client.get("/sitemap.xml", secure=True)
        for name in ("core:home", "career:home", "career:sample_audit", "core:privacy_policy"):
            self.assertContains(sitemap, "https://testserver" + reverse(name) + "</loc>")
        self.assertNotContains(sitemap, "/accounts/")
        self.assertContains(self.client.get("/robots.txt"), "Sitemap:")

    def test_closed_jobs_are_archived(self):
        from datetime import timedelta
        from django.utils import timezone
        from jobs.models import Job

        job = Job.objects.create(title="Closed field vacancy", is_active=True,
                                 is_trending=True, last_date=timezone.localdate() - timedelta(days=1))
        detail = reverse("jobs:job_detail", args=[job.pk])
        for url in ("/", "/jobs/", "/sitemap.xml"):
            self.assertNotContains(self.client.get(url), detail)
        self.assertNotContains(self.client.get(detail), reverse("jobs:apply_job", args=[job.pk]))
