from django.urls import path

from . import views

app_name = "core"


def page(route, name, slug, title, view=views.PageView):
    return path(
        route,
        view.as_view(template_name=f"core/{name}.html", slug=slug, title=title),
        name=name,
    )


urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("contact/", views.ContactView.as_view(), name="contact"),
    path("faq/", views.FAQView.as_view(), name="faq"),
    page("about/", "about", "about", "درباره ما"),
    page("support/", "support", "support", "پشتیبانی", views.SupportView),
    page("privacy/", "privacy", "privacy", "حریم خصوصی"),
    page("terms/", "terms", "terms", "قوانین و مقررات"),
    page("return-policy/", "return_policy", "return-policy", "شرایط بازگشت کالا"),
    page("shipping/", "shipping", "shipping", "شیوه‌های ارسال"),
    page("payment-methods/", "payment_methods", "payment-methods", "شیوه‌های پرداخت"),
]
