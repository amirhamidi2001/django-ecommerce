# معماری فروشگاه لوازم آرایشی و بهداشتی

## فناوری
- Django 5.2 LTS، Python 3.13، PostgreSQL 17، Docker Compose
- رندر سمت سرور با Django Templates (بدون SPA)، و JavaScript ساده فقط در صورت نیاز
- فارسی، RTL، فونت Vazirmatn (محلی)، تاریخ شمسی، منطقهٔ زمانی Asia/Tehran
- قیمت‌ها: عدد صحیح به **تومان**؛ تبدیل به ریال (×۱۰) فقط در اپ `payments`
- فعلاً بدون Redis، Celery و DRF

## اپلیکیشن‌ها (۸ اپ، به ترتیب ساخت)
| # | اپ | مسئولیت | مدل‌های اصلی | صفحات قالب |
|---|----|---------|--------------|------------|
| 1 | accounts | ورود/ثبت‌نام با موبایل و کد پیامکی، پنل کاربری، آدرس‌ها | User, OTP, Address | login, register, account |
| 2 | core | خانه، صفحات ثابت، تماس، تنظیمات سایت | SiteSetting, Banner, Page, FAQ, ContactMessage | index, about, contact, faq, support, privacy, tos, return-policy, shiping-info, payment-methods |
| 3 | catalog | دسته، برند، محصول، تنوع (رنگ/حجم)، جست‌وجو، نظرات، علاقه‌مندی | Category, Brand, Product, ProductVariant, ProductImage, Review, Wishlist | category, product-details, search-results |
| 4 | cart | سبد خرید مبتنی بر session (مهمان هم مجاز) | ندارد | cart |
| 5 | orders | تسویه حساب، روش ارسال، کوپن، سفارش، پیگیری | Order, OrderItem, ShippingMethod, Coupon | checkout, order-confirmation، پیگیری سفارش (جدید) |
| 6 | payments | درگاه زیبال و تراکنش‌ها | Transaction | نتیجهٔ پرداخت (جدید) |
| 7 | blog | مقالات، دسته، نظرات | Post, PostCategory, Comment | blog, blog-details |
| 8 | dashboard | پنل مدیریت اختصاصی (فقط کارکنان) | ندارد | صفحات جدید با Bootstrap RTL |

`404.html` قالب خطای سراسری می‌شود و `starter-page.html` استفاده نمی‌شود.

## تصمیم‌ها بر اساس عرف فروشگاه‌های فارسی
- یک صفحهٔ «ورود / ثبت‌نام» با موبایل و کد یک‌بارمصرف. مدیر با رمز عبور وارد می‌شود.
- افزودن به سبد بدون ورود؛ ورود هنگام تسویه حساب.
- آدرس شامل استان، شهر، نشانی، پلاک، واحد، کد پستی و گیرنده.
- پرداخت فقط آنلاین با زیبال؛ فرم کارت بانکی، PayPal و Apple Pay حذف می‌شوند.
- فیلدهای مخصوص آرایشی: برند، حجم، رنگ، نوع پوست/مو، کشور سازنده، تاریخ انقضا، ترکیبات، روش مصرف.
- ارسال: پست پیشتاز و پیک؛ امکان ارسال رایگان از مبلغ مشخص.
- وضعیت سفارش: در انتظار پرداخت ← پرداخت‌شده ← در حال آماده‌سازی ← ارسال‌شده ← تحویل‌شده (یا لغوشده)، همراه کد رهگیری پست.
- موجودی فقط پس از تأیید موفق پرداخت و داخل transaction کم می‌شود.

## ساختار پروژه
```
.
├── AGENTS.md
├── docs/ARCHITECTURE.md
├── Store/                 # قالب اصلی، فقط خواندنی
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── src/
    ├── manage.py
    ├── config/            # settings, urls, wsgi
    ├── apps/              # هر اپ در مرحلهٔ خودش
    ├── templates/
    │   ├── base.html
    │   ├── partials/      # header, footer
    │   └── <app_name>/
    └── static/            # assets قالب
```

## نکته‌های بررسی قالب (FashionStore از BootstrapMade)
- ۲۳ صفحهٔ HTML با هدر و فوتر یکسان؛ مناسب تبدیل به `base.html` و partialها.
- **پوشهٔ `assets/img` در فایل zip وجود ندارد**؛ همهٔ تصاویر، لوگو و favicon غایب‌اند.
- قالب انگلیسی و LTR است. نسخهٔ RTL بوت‌استرپ موجود است، ولی `main.css` باید راست‌چین شود.
- هدر به صفحه‌هایی لینک دارد که وجود ندارند: orders, returns, settings, track-order, wishlist.
- `forms/contact.php` وجود ندارد و با view جنگو جایگزین می‌شود.
- محتوا پوشاک و الکترونیک است (دلار، سایز، مالیات) و باید بازنویسی شود.
- مجوز نسخهٔ رایگان حفظ لینک سازنده در فوتر را لازم می‌داند.
