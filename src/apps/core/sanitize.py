import copy

import nh3
from django.utils.safestring import mark_safe

# class برای استایل‌های قالب لازم است؛ style و script و رویدادها حذف می‌شوند
ATTRIBUTES = copy.deepcopy(nh3.ALLOWED_ATTRIBUTES)
ATTRIBUTES["*"] = ATTRIBUTES.get("*", set()) | {"class"}


def clean_html(value):
    return mark_safe(nh3.clean(value or "", attributes=ATTRIBUTES))
