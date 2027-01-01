import datetime
import re

from django.core import mail
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.accounts.forms import ProfileForm
from apps.accounts.models import Address, User

PASSWORD = "Str0ng-pass-1403"


def address_data(**extra):
    return {
        "recipient_name": "مریم رضایی", "recipient_mobile": "09121234567",
        "province": "تهران", "city": "تهران", "street": "خیابان آزادی",
        "plaque": "12", "unit": "", "postal_code": "1234567890", **extra,
    }


def make_user(email="user@example.com"):
    return User.objects.create_user(email, PASSWORD, first_name="سارا", last_name="احمدی")


class RegisterTests(TestCase):
    def post(self, **extra):
        data = {
            "first_name": "سارا", "last_name": "احمدی", "email": "New@Example.com",
            "password1": PASSWORD, "password2": PASSWORD, "accept_terms": "on", **extra,
        }
        return self.client.post(reverse("accounts:register"), data)

    def test_registers_logs_in_and_lowercases_email(self):
        self.assertRedirects(self.post(), reverse("accounts:profile"))
        user = User.objects.get()
        self.assertEqual(user.email, "new@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_duplicate_email_in_other_case(self):
        make_user("new@example.com")
        response = self.post(email="NEW@EXAMPLE.COM")
        self.assertIn("email", response.context["form"].errors)
        self.assertEqual(User.objects.count(), 1)

    def test_database_rejects_case_variant(self):
        make_user("new@example.com")
        other = make_user("other@example.com")
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.filter(pk=other.pk).update(email="NEW@example.com")

    def test_terms_required(self):
        self.post(accept_terms="")
        self.assertEqual(User.objects.count(), 0)

    def test_external_next_ignored(self):
        self.assertRedirects(self.post(next="https://evil.example/"), reverse("accounts:profile"))

    def test_superuser_by_email(self):
        admin = User.objects.create_superuser("Admin@Example.com", PASSWORD)
        self.assertEqual(admin.email, "admin@example.com")
        self.assertTrue(admin.is_staff and admin.is_superuser)


class LoginTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.url = reverse("accounts:login")

    def login(self, password=PASSWORD, email="USER@example.com", **extra):
        return self.client.post(self.url, {"username": email, "password": password, **extra})

    def test_correct_login_session_ends_with_browser(self):
        self.assertRedirects(self.login(), reverse("accounts:profile"))
        self.assertTrue(self.client.session.get_expire_at_browser_close())

    def test_remember_me(self):
        self.login(remember="on")
        self.assertFalse(self.client.session.get_expire_at_browser_close())

    def test_wrong_password(self):
        response = self.login("wrong")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].non_field_errors())
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_lockout_is_case_insensitive(self):
        for i in range(5):
            response = self.login("wrong", email="User@example.com" if i % 2 else "user@example.com")
        self.assertEqual(response.status_code, 429)
        self.assertEqual(self.login().status_code, 429)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_lockout_applies_to_admin_login(self):
        User.objects.create_superuser("admin@example.com", PASSWORD)
        url = reverse("admin:login")
        for _ in range(5):
            self.client.post(url, {"username": "ADMIN@example.com", "password": "wrong"})
        response = self.client.post(url, {"username": "admin@example.com", "password": PASSWORD})
        self.assertEqual(response.status_code, 429)

    def test_external_next_rejected_internal_allowed(self):
        for bad in ("https://evil.example/", "//evil.example/"):
            self.client.logout()
            self.assertRedirects(self.login(next=bad), reverse("accounts:profile"))
        self.client.logout()
        target = reverse("accounts:address_list")
        self.assertRedirects(self.login(next=target), target)

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        self.client.post(reverse("accounts:logout"))
        self.assertNotIn("_auth_user_id", self.client.session)


class PasswordTests(TestCase):
    def test_reset_flow(self):
        user = make_user()
        self.client.post(reverse("accounts:password_reset"), {"email": "USER@example.com"})
        self.assertEqual(len(mail.outbox), 1)
        link = re.search(r"http://testserver(\S+)", mail.outbox[0].body).group(1)
        confirm = self.client.get(link, follow=True)
        new = "An0ther-pass-1403"
        response = self.client.post(
            confirm.redirect_chain[-1][0], {"new_password1": new, "new_password2": new}
        )
        self.assertRedirects(response, reverse("accounts:password_reset_complete"))
        user.refresh_from_db()
        self.assertTrue(user.check_password(new))

    def test_reset_unknown_email_sends_nothing(self):
        response = self.client.post(reverse("accounts:password_reset"), {"email": "no@example.com"})
        self.assertRedirects(response, reverse("accounts:password_reset_done"))
        self.assertEqual(mail.outbox, [])

    def test_change_password_keeps_session(self):
        user = make_user()
        self.client.force_login(user)
        new = "An0ther-pass-1403"
        url = reverse("accounts:password_change")
        self.client.post(url, {"old_password": PASSWORD, "new_password1": new, "new_password2": new})
        self.assertEqual(self.client.get(url).status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.check_password(new))


class PanelTests(TestCase):
    def setUp(self):
        self.user = make_user()

    def test_guest_is_redirected(self):
        urls = [reverse(f"accounts:{n}") for n in (
            "profile", "password_change", "address_list", "address_add",
            "orders", "wishlist", "reviews")]
        urls += [reverse(f"accounts:{n}", args=[1]) for n in ("address_edit", "address_delete")]
        for url in urls:
            with self.subTest(url=url):
                self.assertRedirects(
                    self.client.get(url), f"{reverse('accounts:login')}?next={url}",
                    fetch_redirect_response=False,
                )

    def test_all_pages_render(self):
        self.client.force_login(self.user)
        for name in ("profile", "password_change", "address_list", "address_add",
                     "orders", "wishlist", "reviews"):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(f"accounts:{name}")).status_code, 200)

    def test_profile_saves_jalali_date_persian_digits_and_keeps_email(self):
        self.client.force_login(self.user)
        self.client.post(reverse("accounts:profile"), {
            "first_name": "سارا", "last_name": "احمدی", "mobile": "۰۹۱۲۱۲۳۴۵۶۷",
            "birth_date": "۱۳۷۰/۰۱/۰۱", "gender": "female", "email": "hack@example.com",
        })
        self.user.refresh_from_db()
        self.assertEqual(self.user.birth_date, datetime.date(1991, 3, 21))
        self.assertEqual(self.user.mobile, "09121234567")
        self.assertEqual(self.user.email, "user@example.com")

    def test_invalid_jalali_dates(self):
        for value in ("1402/12/30", "1500/01/01", "abc", "1370/13/01"):
            form = ProfileForm({"first_name": "a", "last_name": "b", "birth_date": value})
            self.assertIn("birth_date", form.errors, value)

    def test_address_arabic_digits(self):
        self.client.force_login(self.user)
        self.client.post(reverse("accounts:address_add"), address_data(
            recipient_mobile="٠٩١٢ ١٢٣ ٤٥٦٧", postal_code="۱۲۳۴۵-۶۷۸۹۰"))
        address = Address.objects.get()
        self.assertEqual(address.recipient_mobile, "09121234567")
        self.assertEqual(address.postal_code, "1234567890")

    def test_address_invalid_numbers(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("accounts:address_add"), address_data(
            recipient_mobile="12345", postal_code="123"))
        self.assertEqual(set(response.context["form"].errors), {"recipient_mobile", "postal_code"})

    def test_other_users_address_is_404(self):
        address = Address.objects.create(user=make_user("b@example.com"), **address_data())
        self.client.force_login(self.user)
        for name in ("address_edit", "address_delete", "address_default"):
            with self.subTest(name=name):
                url = reverse(f"accounts:{name}", args=[address.pk])
                self.assertEqual(self.client.post(url, address_data()).status_code, 404)
        self.assertTrue(Address.objects.filter(pk=address.pk, is_default=False).exists())

    def test_single_default(self):
        self.client.force_login(self.user)
        first = Address.objects.create(user=self.user, **address_data(is_default=True))
        self.client.post(reverse("accounts:address_add"), address_data(is_default="on"))
        self.assertEqual(Address.objects.filter(is_default=True).count(), 1)
        self.client.post(reverse("accounts:address_default", args=[first.pk]))
        self.assertEqual(list(Address.objects.filter(is_default=True)), [first])
        second = Address.objects.exclude(pk=first.pk).get()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Address.objects.filter(pk=second.pk).update(is_default=True)

    def test_delete_needs_post(self):
        self.client.force_login(self.user)
        address = Address.objects.create(user=self.user, **address_data())
        url = reverse("accounts:address_delete", args=[address.pk])
        self.client.get(url)
        self.assertTrue(Address.objects.exists())
        self.client.post(url)
        self.assertFalse(Address.objects.exists())


class AdminTests(TestCase):
    def test_admin_pages_and_second_default_address(self):
        admin = User.objects.create_superuser("admin@example.com", PASSWORD)
        Address.objects.create(user=admin, **address_data(is_default=True))
        self.client.force_login(admin)
        for name in ("accounts_user_add", "accounts_user_changelist", "accounts_address_add"):
            self.assertEqual(self.client.get(reverse(f"admin:{name}")).status_code, 200)
        self.client.post(reverse("admin:accounts_user_add"), {
            "email": "Staff@Example.com", "usable_password": "true",
            "password1": PASSWORD, "password2": PASSWORD})
        self.assertTrue(User.objects.filter(email="staff@example.com").exists())
        self.client.post(reverse("admin:accounts_address_add"),
                         address_data(user=admin.pk, is_default="on"))
        self.assertEqual(Address.objects.count(), 2)
        self.assertEqual(Address.objects.filter(is_default=True).count(), 1)
