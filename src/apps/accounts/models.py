from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models, transaction
from django.db.models.functions import Lower

from .fields import DigitsField
from .managers import UserManager
from .provinces import PROVINCES

mobile_validator = RegexValidator(r"^09[0-9]{9}\Z", "شمارهٔ موبایل باید ۱۱ رقم و با ۰۹ شروع شود.")
postal_code_validator = RegexValidator(r"^[0-9]{10}\Z", "کد پستی باید ۱۰ رقم باشد.")


class User(AbstractUser):
    class Gender(models.TextChoices):
        FEMALE = "female", "زن"
        MALE = "male", "مرد"

    username = None
    email = models.EmailField(
        "ایمیل", unique=True,
        error_messages={"unique": "کاربری با این ایمیل از قبل وجود دارد."},
    )
    mobile = DigitsField("موبایل", max_length=11, blank=True, validators=[mobile_validator])
    birth_date = models.DateField("تاریخ تولد", null=True, blank=True)
    gender = models.CharField("جنسیت", max_length=6, choices=Gender.choices, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta(AbstractUser.Meta):
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                name="accounts_user_email_ci_unique",
                violation_error_message="کاربری با این ایمیل از قبل وجود دارد.",
            ),
        ]

    def clean(self):
        super().clean()
        self.email = self.email.lower()

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)


class Address(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="addresses", verbose_name="کاربر",
    )
    recipient_name = models.CharField("نام گیرنده", max_length=100)
    recipient_mobile = DigitsField("موبایل گیرنده", max_length=11, validators=[mobile_validator])
    province = models.CharField("استان", max_length=40, choices=PROVINCES)
    city = models.CharField("شهر", max_length=60)
    street = models.TextField("نشانی", max_length=500)
    plaque = models.CharField("پلاک", max_length=10)
    unit = models.CharField("واحد", max_length=10, blank=True)
    postal_code = DigitsField("کد پستی", max_length=10, validators=[postal_code_validator])
    is_default = models.BooleanField("آدرس پیش‌فرض", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "آدرس"
        verbose_name_plural = "آدرس‌ها"
        ordering = ["-is_default", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user"], condition=models.Q(is_default=True),
                name="accounts_address_one_default_per_user",
            ),
        ]

    def __str__(self):
        return f"{self.recipient_name} - {self.city}"

    def validate_constraints(self, exclude=None):
        # save() پیش‌فرض قبلی را برمی‌دارد، پس خطای اعتبارسنجی لازم نیست
        super().validate_constraints(exclude={*(exclude or ()), "user"})

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.is_default:
                # قفل روی کاربر تا دو درخواست هم‌زمان تداخل نکنند
                User.objects.select_for_update().get(pk=self.user_id)
                Address.objects.filter(user_id=self.user_id, is_default=True).exclude(
                    pk=self.pk
                ).update(is_default=False)
            super().save(*args, **kwargs)
