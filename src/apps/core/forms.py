from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    # تله برای ربات‌ها: کاربر واقعی آن را نمی‌بیند
    website = forms.CharField(required=False)

    class Meta:
        model = ContactMessage
        fields = ("name", "email", "subject", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 6})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs["class"] = "form-control"
            if self.is_bound and name in self.errors:
                field.widget.attrs["class"] += " is-invalid"
        self.fields["email"].widget.attrs["dir"] = "ltr"
        self.fields["website"].widget.attrs.update(tabindex="-1", autocomplete="off")
