# فروشگاه لوازم آرایشی و بهداشتی

Django 5.2 LTS، PostgreSQL 17، Docker Compose. معماری: `docs/ARCHITECTURE.md`.

## راه‌اندازی
```bash
cp .env.example .env      # SECRET_KEY و POSTGRES_PASSWORD را تغییر بده
docker compose up --build
```
سایت: <http://localhost:8000>

در ترمینال دیگر:
```bash
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser   # ایمیل و رمز
docker compose exec web python manage.py seed_core          # دادهٔ اولیه
docker compose exec web python manage.py test
```
اگر از مرحلهٔ قبل image ساخته‌اید، `--build` لازم است (وابستگی django-axes).

- ورود و ثبت‌نام: `/accounts/login/` و `/accounts/register/`
- مدیریت: مسیر `ADMIN_URL` در `.env` (پیش‌فرض `/admin/`)
- ایمیل بازیابی رمز با `DEBUG=True` در لاگ `web` چاپ می‌شود.
- رفع قفل ورود: `docker compose exec web python manage.py axes_reset`

تنظیمات سایت، بنرها، صفحه‌ها، پرسش‌ها و پیام‌ها در admin مدیریت می‌شوند.
پس از دریافت کد جدید: `docker compose up --build` (وابستگی nh3) و سپس `migrate`.

## بازسازی main.rtl.css
از ریشهٔ مخزن (rtlcss با نسخهٔ ثابت در کانتینر موقت):
```bash
docker run --rm -v "$PWD/src/static/css:/css" -w /css node:22-alpine \
  npx --yes rtlcss@4.3.0 main.css main.rtl.css
```

## منابع
قالب FashionStore از BootstrapMade (لینک سازنده در فوتر باید بماند) و فونت Vazirmatn (مجوز OFL).
