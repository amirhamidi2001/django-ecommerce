DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "0123456789" * 2)


def to_english_digits(value):
    return value.translate(DIGITS)


def clean_number(value):
    """ارقام فارسی/عربی را انگلیسی و فاصله و خط تیره را حذف می‌کند."""
    return "".join(to_english_digits(value).split()).replace("-", "")


def axes_username(request, credentials=None):
    """کلید قفل ورود، مستقل از بزرگی و کوچکی حروف (برای ورود سایت و admin)."""
    data = credentials or request.POST
    return (data.get("username") or "").strip().lower()
