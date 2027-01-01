from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView

from apps.core.models import SiteSetting

from . import forms
from .models import Address, User


def safe_next(request, fallback):
    target = request.POST.get("next") or request.GET.get("next")
    if target and url_has_allowed_host_and_scheme(
        target, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return target
    return fallback


class RegisterView(CreateView):
    form_class = forms.RegisterForm
    template_name = "accounts/register.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("accounts:profile")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        self.object = form.save()
        login(self.request, self.object, backend="django.contrib.auth.backends.ModelBackend")
        self.request.session.set_expiry(0)
        return redirect(safe_next(self.request, reverse_lazy("accounts:profile")))

    def get_context_data(self, **kwargs):
        return super().get_context_data(next=safe_next(self.request, ""), **kwargs)


class LoginView(auth_views.LoginView):
    form_class = forms.LoginForm
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        remember = form.cleaned_data["remember"]
        # صفر یعنی با بستن مرورگر تمام شود
        self.request.session.set_expiry(settings.SESSION_COOKIE_AGE if remember else 0)
        return response


class PasswordResetView(auth_views.PasswordResetView):
    form_class = forms.PasswordResetForm
    template_name = "accounts/password_reset_form.html"
    email_template_name = "accounts/password_reset_email.txt"
    subject_template_name = "accounts/password_reset_subject.txt"
    success_url = reverse_lazy("accounts:password_reset_done")

    def form_valid(self, form):
        self.extra_email_context = {"store_name": SiteSetting.load().store_name}
        return super().form_valid(form)


class PasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    form_class = forms.SetPasswordForm
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:password_reset_complete")


class ProfileView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = forms.ProfileForm
    template_name = "accounts/profile.html"
    success_url = reverse_lazy("accounts:profile")
    success_message = "اطلاعات شما ذخیره شد."

    def get_object(self, queryset=None):
        # نمونهٔ جدا تا دادهٔ نامعتبر فرم در هدر دیده نشود
        return User.objects.get(pk=self.request.user.pk)


class PasswordChangeView(SuccessMessageMixin, auth_views.PasswordChangeView):
    form_class = forms.PasswordChangeForm
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("accounts:password_change")
    success_message = "رمز عبور تغییر کرد."


class OwnAddressMixin(LoginRequiredMixin):
    """فقط آدرس‌های خود کاربر؛ آدرس دیگران 404 می‌شود."""

    success_url = reverse_lazy("accounts:address_list")

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)


class AddressListView(OwnAddressMixin, ListView):
    template_name = "accounts/address_list.html"
    context_object_name = "addresses"


class AddressCreateView(OwnAddressMixin, SuccessMessageMixin, CreateView):
    form_class = forms.AddressForm
    template_name = "accounts/address_form.html"
    success_message = "آدرس اضافه شد."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class AddressUpdateView(OwnAddressMixin, SuccessMessageMixin, UpdateView):
    form_class = forms.AddressForm
    template_name = "accounts/address_form.html"
    success_message = "آدرس ذخیره شد."


class AddressDeleteView(OwnAddressMixin, SuccessMessageMixin, DeleteView):
    template_name = "accounts/address_confirm_delete.html"
    success_message = "آدرس حذف شد."


@require_POST
@login_required
def set_default_address(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    address.is_default = True
    address.save()
    messages.success(request, "آدرس پیش‌فرض تغییر کرد.")
    return redirect("accounts:address_list")


class EmptySectionView(LoginRequiredMixin, TemplateView):
    template_name = "accounts/empty_section.html"
    title = ""
