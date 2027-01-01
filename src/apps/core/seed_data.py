DRAFT = (
    '<div class="alert alert-warning"><strong>پیش‌نویس:</strong> '
    "این متن هنوز بررسی و تأیید نشده است. موارد داخل [ ] باید تکمیل شوند.</div>"
)


def sections(*items):
    return "".join(
        f'<div class="content-section"><h3>{title}</h3><p>{text}</p></div>' for title, text in items
    )


def legal(wrapper, *items):
    return f'{DRAFT}<div class="{wrapper}">{sections(*items)}</div>'


def cards(card_class, items):
    body = "".join(
        f'<div class="col-md-6 col-lg-4"><div class="{card_class}">'
        f'<div class="card-content"><div class="icon-box"><i class="bi {icon}"></i></div>'
        f"<h4>{title}</h4><p>{text}</p></div></div></div>"
        for icon, title, text in items
    )
    return f'<div class="row g-4">{body}</div>'


PAGES = {
    "about": {
        "title": "درباره ما",
        "content": (
            '<div class="text-center mb-5"><h2 class="about-title">مراقبت و زیبایی، یک‌جا</h2>'
            '<p class="about-description">فروشگاه اینترنتی لوازم آرایشی و بهداشتی برای مراقبت از پوست و مو.</p></div>'
            + cards("content-card p-4 text-center h-100 border rounded-4", [
                ("bi-droplet", "مراقبت از پوست", "محصولاتی برای انواع پوست و نیازهای روزمره."),
                ("bi-scissors", "مراقبت از مو", "شوینده‌ها و مراقبت‌کننده‌های مناسب انواع مو."),
                ("bi-brush", "آرایش", "لوازم آرایشی در رنگ‌ها و حجم‌های گوناگون."),
            ])
        ),
    },
    "support": {"title": "پشتیبانی", "content": ""},
    "privacy": {
        "title": "حریم خصوصی (پیش‌نویس)",
        "content": legal(
            "privacy-sections",
            ("اطلاعاتی که دریافت می‌کنیم", "نام، ایمیل، موبایل، آدرس و اطلاعات سفارش."),
            ("کاربرد اطلاعات", "برای پردازش و ارسال سفارش و پاسخ‌گویی به شما."),
            ("اشتراک‌گذاری", "تنها به اندازهٔ لازم با [شرکت ارسال و درگاه پرداخت]."),
            ("کوکی‌ها", "برای نگه‌داشتن ورود شما و سبد خرید."),
            ("درخواست‌های شما", "برای اصلاح یا حذف اطلاعات از [راه تماس] اقدام کنید."),
        ),
    },
    "terms": {
        "title": "قوانین و مقررات (پیش‌نویس)",
        "content": legal(
            "tos-content",
            ("پذیرش قوانین", "استفاده از فروشگاه به معنی پذیرش این قوانین است."),
            ("حساب کاربری", "مسئولیت حفظ رمز عبور با کاربر است."),
            ("سفارش و قیمت", "قیمت‌ها به تومان‌اند. [شرایط لغو سفارش]"),
            ("مسئولیت‌ها", "[حدود مسئولیت فروشگاه و شیوهٔ رسیدگی به اختلاف]"),
        ),
    },
    "return-policy": {
        "title": "شرایط بازگشت کالا (پیش‌نویس)",
        "content": legal(
            "return-sections",
            ("مهلت بازگشت", "درخواست بازگشت تا [تعداد] روز پس از دریافت ثبت شود."),
            ("شرایط کالا", "کالا استفاده‌نشده، با پلمب و بسته‌بندی سالم باشد."),
            ("استثناها", "[کالاهای بهداشتی که پس از باز شدن پلمب پذیرفته نمی‌شوند]"),
            ("بازگشت وجه", "پس از بررسی کالا، ظرف [مدت] به [روش] بازگردانده می‌شود."),
        ),
    },
    "shipping": {
        "title": "شیوه‌های ارسال (پیش‌نویس)",
        "content": DRAFT + cards("delivery-card p-4 text-center h-100 border rounded-4", [
            ("bi-box-seam", "پست پیشتاز", "زمان تحویل: [مدت] · هزینه: [مبلغ] تومان"),
            ("bi-bicycle", "پیک", "محدوده: [شهرها] · هزینه: [مبلغ] تومان"),
            ("bi-gift", "ارسال رایگان", "برای سفارش‌های بالاتر از [مبلغ] تومان."),
        ]),
    },
    "payment-methods": {
        "title": "شیوه‌های پرداخت",
        "content": cards("payment-card p-4 text-center h-100 border rounded-4", [
            ("bi-credit-card", "پرداخت اینترنتی", "پرداخت آنلاین از طریق درگاه زیبال."),
            ("bi-shield-lock", "اطلاعات کارت", "اطلاعات کارت فقط در صفحهٔ درگاه بانکی وارد می‌شود."),
        ]),
    },
}

FAQS = [
    {"category": "حساب کاربری", "order": 1, "question": "چطور ثبت‌نام کنم؟",
     "answer": "از دکمهٔ «ورود / ثبت‌نام» بالای صفحه، با ایمیل و رمز عبور حساب بسازید."},
    {"category": "حساب کاربری", "order": 2, "question": "رمز عبورم را فراموش کرده‌ام.",
     "answer": "در صفحهٔ ورود، گزینهٔ بازیابی رمز عبور را انتخاب کنید."},
    {"category": "حساب کاربری", "order": 3, "question": "آدرس‌هایم را کجا مدیریت کنم؟",
     "answer": "در بخش «حساب من»، قسمت آدرس‌ها."},
]

BANNERS = [
    {"position": "hero", "order": 1, "title": "مراقبت و زیبایی، یک‌جا",
     "subtitle": "فروشگاه لوازم آرایشی و بهداشتی", "link": "/about/", "button_text": "درباره ما"},
]
