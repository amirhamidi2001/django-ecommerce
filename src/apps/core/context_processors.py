from django.utils.functional import SimpleLazyObject

from .models import SiteSetting


def site_settings(request):
    return {"shop": SimpleLazyObject(SiteSetting.load)}
