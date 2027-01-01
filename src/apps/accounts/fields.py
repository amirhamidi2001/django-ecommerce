from django import forms
from django.db import models

from .utils import clean_number


class DigitsFormField(forms.CharField):
    def to_python(self, value):
        return clean_number(super().to_python(value) or "")

    def widget_attrs(self, widget):
        # طول پس از نرمال‌سازی بررسی می‌شود، نه در مرورگر
        return {"dir": "ltr", "inputmode": "numeric"}


class DigitsField(models.CharField):
    """رشتهٔ عددی؛ ارقام پیش از اعتبارسنجی و ذخیره انگلیسی می‌شوند."""

    def to_python(self, value):
        value = super().to_python(value)
        return value if value is None else clean_number(value)

    def pre_save(self, instance, add):
        value = self.to_python(getattr(instance, self.attname))
        setattr(instance, self.attname, value)
        return value

    def formfield(self, **kwargs):
        return super().formfield(**{"form_class": DigitsFormField, **kwargs})
