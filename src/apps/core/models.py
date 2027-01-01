from django.core.validators import RegexValidator
from django.db import models

from .sanitize import clean_html

link_validator = RegexValidator(
    r"^(/(?![/\\])|https?://)\S*\Z",
    "لینک باید با / (داخل سایت) یا http:// و https:// شروع شود.",
)
DEFAULT_STORE_NAME = "فروشگاه زیبایی"


class SiteSetting(models.Model):
    store_name = models.CharField("نام فروشگاه", max_length=100, default=DEFAULT_STORE_NAME)
    logo = models.ImageField("لوگو", upload_to="site/", blank=True)
    phone = models.CharField("تلفن", max_length=30, blank=True)
    email = models.EmailField("ایمیل", blank=True)
    address = models.TextField("نشانی", max_length=300, blank=True)
    working_hours = models.TextField("ساعت کاری", max_length=200, blank=True)
    instagram = models.URLField("اینستاگرام", blank=True)
    telegram = models.URLField("تلگرام", blank=True)
    whatsapp = models.URLField("واتساپ", blank=True)
    footer_text = models.TextField(
        "متن کوتاه فوتر", max_length=300, blank=True,
        default="فروشگاه اینترنتی لوازم آرایشی و بهداشتی.",
    )

    class Meta:
        verbose_name = "تنظیمات سایت"
        verbose_name_plural = "تنظیمات سایت"

    def __str__(self):
        return "تنظیمات سایت"

    def save(self, *args, **kwargs):
        self.pk = 1  # تنها یک رکورد
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        """بدون نوشتن در دیتابیس؛ اگر رکوردی نباشد مقادیر پیش‌فرض."""
        return cls.objects.filter(pk=1).first() or cls()


class Banner(models.Model):
    class Position(models.TextChoices):
        HERO = "hero", "اسلایدر اصلی"
        PROMO = "promo", "بنر تبلیغاتی"

    title = models.CharField("عنوان", max_length=120)
    subtitle = models.CharField("زیرعنوان", max_length=250, blank=True)
    image = models.ImageField("تصویر", upload_to="banners/", blank=True)
    link = models.CharField("لینک", max_length=300, blank=True, validators=[link_validator])
    button_text = models.CharField("متن دکمه", max_length=40, blank=True)
    position = models.CharField("جایگاه", max_length=10, choices=Position.choices)
    order = models.PositiveIntegerField("ترتیب", default=0)
    is_active = models.BooleanField("فعال", default=True)

    class Meta:
        verbose_name = "بنر"
        verbose_name_plural = "بنرها"
        ordering = ["order", "pk"]

    def __str__(self):
        return self.title


class Page(models.Model):
    title = models.CharField("عنوان", max_length=150)
    slug = models.SlugField("نامک", unique=True)
    content = models.TextField("محتوا (HTML)", blank=True)
    meta_description = models.CharField("توضیح متا", max_length=160, blank=True)
    is_active = models.BooleanField("فعال", default=True)

    class Meta:
        verbose_name = "صفحه"
        verbose_name_plural = "صفحه‌ها"
        ordering = ["title"]

    def __str__(self):
        return self.title

    @property
    def safe_content(self):
        return clean_html(self.content)


class FAQ(models.Model):
    category = models.CharField("دسته", max_length=60)
    question = models.CharField("پرسش", max_length=250)
    answer = models.TextField("پاسخ")
    order = models.PositiveIntegerField("ترتیب", default=0)
    is_active = models.BooleanField("فعال", default=True)

    class Meta:
        verbose_name = "پرسش متداول"
        verbose_name_plural = "پرسش‌های متداول"
        ordering = ["category", "order", "pk"]

    def __str__(self):
        return self.question


class ContactMessage(models.Model):
    name = models.CharField("نام", max_length=100)
    email = models.EmailField("ایمیل")
    subject = models.CharField("موضوع", max_length=150)
    message = models.TextField("متن", max_length=3000)
    created_at = models.DateTimeField("زمان", auto_now_add=True)
    is_read = models.BooleanField("خوانده‌شده", default=False)

    class Meta:
        verbose_name = "پیام تماس"
        verbose_name_plural = "پیام‌های تماس"
        ordering = ["-created_at"]

    def __str__(self):
        return self.subject
