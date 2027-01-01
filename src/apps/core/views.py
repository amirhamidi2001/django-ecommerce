from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView

from .forms import ContactForm
from .models import FAQ, Banner, Page


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        banners = list(Banner.objects.filter(is_active=True))
        return super().get_context_data(
            hero_banners=[b for b in banners if b.position == Banner.Position.HERO],
            promo_banners=[b for b in banners if b.position == Banner.Position.PROMO],
            **kwargs,
        )


class PageView(TemplateView):
    """صفحهٔ متنی: نبودن رکورد -> پیام خالی (200)، رکورد غیرفعال -> 404."""

    slug = ""
    title = ""

    def get_context_data(self, **kwargs):
        page = Page.objects.filter(slug=self.slug).first()
        if page and not page.is_active:
            raise Http404
        return super().get_context_data(
            page=page, heading=page.title if page else self.title, **kwargs
        )


class SupportView(PageView):
    def get_context_data(self, **kwargs):
        return super().get_context_data(
            faqs=FAQ.objects.filter(is_active=True)[:5], **kwargs
        )


class FAQView(TemplateView):
    template_name = "core/faq.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(faqs=FAQ.objects.filter(is_active=True), **kwargs)


class ContactView(FormView):
    template_name = "core/contact.html"
    form_class = ContactForm
    success_url = reverse_lazy("core:contact")

    def form_valid(self, form):
        if not form.cleaned_data["website"]:
            key = f"contact:{self.request.META.get('REMOTE_ADDR', '')}"
            if not cache.add(key, True, settings.CONTACT_RATE_SECONDS):
                form.add_error(None, "پیام قبلی شما ثبت شده است. کمی بعد دوباره تلاش کنید.")
                return self.form_invalid(form)
            form.save()
        # به ربات هم همان پاسخ موفق داده می‌شود
        messages.success(self.request, "پیام شما ثبت شد. سپاس از تماس شما.")
        return redirect(self.success_url)
