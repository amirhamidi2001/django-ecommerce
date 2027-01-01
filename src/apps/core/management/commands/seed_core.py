from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.models import FAQ, Banner, Page, SiteSetting
from apps.core.seed_data import BANNERS, FAQS, PAGES


class Command(BaseCommand):
    help = "دادهٔ اولیه؛ رکوردهای موجود را تغییر نمی‌دهد."

    @transaction.atomic
    def handle(self, *args, **options):
        SiteSetting.objects.get_or_create(pk=1)
        for slug, data in PAGES.items():
            Page.objects.get_or_create(slug=slug, defaults=data)
        # کلید طبیعی ندارند؛ فقط در جدول خالی ساخته می‌شوند تا ویرایش مدیر تکرار نشود
        if not FAQ.objects.exists():
            FAQ.objects.bulk_create(FAQ(**item) for item in FAQS)
        if not Banner.objects.exists():
            Banner.objects.bulk_create(Banner(**item) for item in BANNERS)
        self.stdout.write(self.style.SUCCESS("دادهٔ اولیه آماده است."))
