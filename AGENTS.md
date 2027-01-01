# راهنمای کار روی پروژه

**پیش از هر تغییر، `docs/ARCHITECTURE.md` را کامل بخوان.**

## اجرا
- `cp .env.example .env`
- `docker compose exec web python manage.py migrate`
- `docker compose up --build`
- `docker compose exec web python manage.py check`
- `docker compose exec web python manage.py test`

## قواعد کد
- اپ‌ها در `src/apps/` (نام کامل: `apps.<name>`).
- قالب‌ها در `src/templates/<app>/`.
- هر URL با namespace (`app_name`).
- متن رابط کاربری فارسی و راست‌چین.
- قیمت‌ها عدد صحیح به تومان؛ تبدیل به ریال فقط در اپ `payments`.
- برای هر اپ تست بنویس.
- `Store/` فقط خواندنی است.
- `static/css/main.css` و `main.rtl.css` را دستی ویرایش نکن؛ تغییرات در `custom.css`.

## accounts
- کاربر: `accounts.User` با ورود ایمیلی (بدون username). همیشه با `settings.AUTH_USER_MODEL` ارجاع بده.
- **تفاوت با ARCHITECTURE.md:** ورود با ایمیل و رمز است، نه موبایل و کد پیامکی (مدل OTP وجود ندارد).
- پیش از اولین اجرا: `docker compose exec web python manage.py migrate`
- مدیر: `docker compose exec web python manage.py createsuperuser`
- ارقام ورودی با `DigitsField` یا `to_english_digits` نرمال می‌شوند.
- ورود در تست‌ها با `force_login` (`client.login` با axes کار نمی‌کند).

## core
- دادهٔ اولیه: `docker compose exec web python manage.py seed_core` (تکرارش بی‌خطر است).
- نام و اطلاعات تماس فروشگاه از `SiteSetting` (متغیر `shop` در قالب‌ها؛ `site` را خود Django در صفحهٔ ورود استفاده می‌کند)؛ در قالب ثابت‌نویسی نکن.
- HTML مدیر همیشه از `apps.core.sanitize.clean_html` عبور کند.
- نامک صفحه‌های متنی: about, support, privacy, terms, return-policy, shipping, payment-methods.
- بخش‌های محصول خانه: `templates/core/partials/` (برای مرحلهٔ catalog).
