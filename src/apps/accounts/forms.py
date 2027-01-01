import datetime

import jdatetime
from django import forms
from django.contrib.auth import forms as auth_forms

from .models import Address, User
from .utils import to_english_digits

LTR = {"dir": "ltr"}
PASSWORD_LABELS = {
    "password": "رمز عبور",
    "password1": "رمز عبور",
    "password2": "تکرار رمز عبور",
    "old_password": "رمز عبور فعلی",
    "new_password1": "رمز عبور جدید",
    "new_password2": "تکرار رمز عبور جدید",
}


class BootstrapMixin:
    """کلاس‌های بوت‌استرپ و is-invalid را روی ویجت‌ها می‌گذارد."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.label = PASSWORD_LABELS.get(name, field.label)
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = "form-check-input"
            elif isinstance(widget, forms.RadioSelect):
                widget.attrs["class"] = "form-check-input"
            elif isinstance(widget, forms.Select):
                widget.attrs["class"] = "form-select"
            else:
                widget.attrs["class"] = "form-control"
            if isinstance(widget, (forms.PasswordInput, forms.EmailInput)):
                widget.attrs["dir"] = "ltr"

    def full_clean(self):
        super().full_clean()
        for name in self.errors:
            if name in self.fields:
                attrs = self.fields[name].widget.attrs
                if "is-invalid" not in attrs.get("class", ""):
                    attrs["class"] = f"{attrs.get('class', '')} is-invalid"


class RegisterForm(BootstrapMixin, auth_forms.UserCreationForm):
    first_name = forms.CharField(label="نام", max_length=150)
    last_name = forms.CharField(label="نام خانوادگی", max_length=150)
    accept_terms = forms.BooleanField(
        label="قوانین و مقررات را می‌پذیرم",
        error_messages={"required": "برای ثبت‌نام باید قوانین را بپذیرید."},
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("کاربری با این ایمیل از قبل وجود دارد.")
        return email


class LoginForm(BootstrapMixin, auth_forms.AuthenticationForm):
    remember = forms.BooleanField(label="مرا به خاطر بسپار", required=False)

    error_messages = {
        "invalid_login": "ایمیل یا رمز عبور نادرست است.",
        "inactive": "این حساب غیرفعال است.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "ایمیل"
        self.fields["username"].widget.input_type = "email"
        self.fields["username"].widget.attrs.update(LTR, autocomplete="email")

    def clean_username(self):
        return self.cleaned_data["username"].lower()


class PasswordResetForm(BootstrapMixin, auth_forms.PasswordResetForm):
    pass


class SetPasswordForm(BootstrapMixin, auth_forms.SetPasswordForm):
    pass


class PasswordChangeForm(BootstrapMixin, auth_forms.PasswordChangeForm):
    pass


class JalaliDateField(forms.CharField):
    """ورودی شمسی (۱۳۷۰/۰۵/۲۱)، خروجی date میلادی."""

    default_error_messages = {"invalid": "تاریخ را به شکل ۱۳۷۰/۰۵/۲۱ وارد کنید."}

    def prepare_value(self, value):
        if isinstance(value, datetime.date):
            return jdatetime.date.fromgregorian(date=value).strftime("%Y/%m/%d")
        return value

    def to_python(self, value):
        value = to_english_digits(super().to_python(value) or "").replace("-", "/")
        if not value:
            return None
        try:
            year, month, day = (int(part) for part in value.split("/"))
            if not 1280 <= year <= 1500:
                raise ValueError
            result = jdatetime.date(year, month, day).togregorian()
        except ValueError:
            raise forms.ValidationError(self.error_messages["invalid"], code="invalid")
        if result > datetime.date.today():
            raise forms.ValidationError("تاریخ تولد نمی‌تواند در آینده باشد.")
        return result

    def has_changed(self, initial, data):
        return self.prepare_value(initial) != to_english_digits(data or "")


class ProfileForm(BootstrapMixin, forms.ModelForm):
    birth_date = JalaliDateField(
        label="تاریخ تولد (شمسی)", required=False,
        widget=forms.TextInput(attrs={"dir": "ltr", "placeholder": "1370/05/21"}),
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "mobile", "birth_date", "gender")
        widgets = {"gender": forms.RadioSelect}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = True
        self.fields["last_name"].required = True
        self.fields["gender"].choices = [("", "ترجیح می‌دهم نگویم"), *User.Gender.choices]


class AddressForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Address
        fields = (
            "recipient_name", "recipient_mobile", "province", "city",
            "street", "plaque", "unit", "postal_code", "is_default",
        )
        widgets = {"street": forms.Textarea(attrs={"rows": 3})}
