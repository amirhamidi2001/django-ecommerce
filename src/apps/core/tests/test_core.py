from io import StringIO

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.core.models import FAQ, Banner, ContactMessage, Page, SiteSetting

PAGES = ("home", "about", "contact", "faq", "support", "privacy", "terms",
         "return_policy", "shipping", "payment_methods")
MESSAGE = {"name": "سارا", "email": "a@example.com", "subject": "پرسش", "message": "سلام"}


class PageTests(TestCase):
    def assert_all_ok(self):
        for name in PAGES:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(f"core:{name}")).status_code, 200)

    def test_empty_database(self):
        self.assert_all_ok()
        self.assertFalse(SiteSetting.objects.exists())

    def test_seeded_database(self):
        call_command("seed_core", stdout=StringIO())
        self.assert_all_ok()

    def test_script_is_removed(self):
        Page.objects.create(
            slug="about", title="x",
            content='<p class="lead" onclick="x()">سلام</p><script>alert(1)</script>'
                    '<a href="javascript:alert(2)">y</a><iframe src="https://x"></iframe>',
        )
        response = self.client.get(reverse("core:about"))
        self.assertContains(response, '<p class="lead">سلام</p>')
        for bad in ("alert(", "onclick", "<iframe"):
            self.assertNotContains(response, bad)

    def test_inactive_page_is_404(self):
        Page.objects.create(slug="privacy", title="x", content="راز", is_active=False)
        response = self.client.get(reverse("core:privacy"))
        self.assertContains(response, "صفحه پیدا نشد", status_code=404)

    def test_inactive_banner_and_faq_hidden(self):
        Banner.objects.create(title="بنر-فعال", position="hero")
        Banner.objects.create(title="بنر-پنهان", position="hero", is_active=False)
        Banner.objects.create(title="تبلیغ-پنهان", position="promo", is_active=False)
        FAQ.objects.create(category="c", question="پرسش-پنهان", answer="a", is_active=False)
        home = self.client.get(reverse("core:home"))
        self.assertContains(home, "بنر-فعال")
        self.assertNotContains(home, "پنهان")
        self.assertNotContains(self.client.get(reverse("core:faq")), "پرسش-پنهان")

    def test_settings_in_header_and_footer(self):
        SiteSetting.objects.create(store_name="گلستان", phone="021-1234")
        self.assertContains(self.client.get(reverse("core:contact")), "021-1234")
        self.assertContains(self.client.get(reverse("accounts:login")), "گلستان")

    def test_500_renders_without_context(self):
        from django.template.loader import render_to_string

        self.assertIn('dir="rtl"', render_to_string("500.html"))


class ContactTests(TestCase):
    url = "/contact/"

    def setUp(self):
        cache.clear()

    def test_message_saved(self):
        response = self.client.post(self.url, MESSAGE, follow=True)
        self.assertContains(response, "پیام شما ثبت شد")
        self.assertEqual(ContactMessage.objects.get().subject, "پرسش")

    def test_honeypot(self):
        self.client.post(self.url, {**MESSAGE, "website": "http://spam.example"})
        self.assertFalse(ContactMessage.objects.exists())

    def test_rate_limit(self):
        self.client.post(self.url, MESSAGE)
        response = self.client.post(self.url, MESSAGE)
        self.assertTrue(response.context["form"].non_field_errors())
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_invalid(self):
        response = self.client.post(self.url, {**MESSAGE, "email": "bad"})
        self.assertIn("email", response.context["form"].errors)
        self.assertFalse(ContactMessage.objects.exists())

    def test_csrf_required(self):
        client = self.client_class(enforce_csrf_checks=True)
        self.assertEqual(client.post(self.url, MESSAGE).status_code, 403)


class SeedTests(TestCase):
    def test_idempotent_and_keeps_admin_changes(self):
        call_command("seed_core", stdout=StringIO())
        counts = [m.objects.count() for m in (Page, FAQ, Banner, SiteSetting)]
        Page.objects.filter(slug="about").update(content="ویرایش مدیر")
        SiteSetting.objects.update(store_name="نام مدیر")
        Banner.objects.update(title="عنوان مدیر")
        call_command("seed_core", stdout=StringIO())
        self.assertEqual([m.objects.count() for m in (Page, FAQ, Banner, SiteSetting)], counts)
        self.assertEqual(Page.objects.get(slug="about").content, "ویرایش مدیر")
        self.assertEqual(SiteSetting.load().store_name, "نام مدیر")
        self.assertEqual(Banner.objects.get().title, "عنوان مدیر")
