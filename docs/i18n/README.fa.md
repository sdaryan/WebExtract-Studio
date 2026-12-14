# WebExtract Studio 1.0.0 · فارسی

[English](../../README.md) · [LICENSE](../../LICENSE) · [AI](../../ai_plugins/README.md) · [راهنمای تفصیلی](../../README.fa.md)

## استخراج از صفحه‌های مجاز

WebExtract Studio برای استخراج جدول‌ها و فهرست‌های HTML ایستا طراحی شده است. در رابط فارسی ردیف‌ها را انتخاب کنید، نمونه را ببینید و خروجی Excel، CSV یا JSONL بگیرید. اطلاعات هر صفحه در SQLite ثبت می‌شود. زمان‌بندی فقط تا وقتی برنامه باز است کار می‌کند.

## نصب و اجرای آزمایشی

**ویندوز:** برای اجرای سورس با دوبار کلیک روی [run.bat](../../run.bat)، [راهنمای شروع سریع](../../START-HERE.fa.md) را بخوانید. روش دستی جایگزین در ادامه آمده است.

**1.** سورس را از مخزن معتبر دریافت و از حالت فشرده خارج کنید. در پوشهٔ اصلی با Python 3.11 محیط مجازی بسازید.

```sh
python -m venv .venv
```

**2.** Linux / macOS: `source .venv/bin/activate` · Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

پس از فعال‌سازی محیط، وابستگی‌ها و مرورگر را نصب و نمونهٔ محلی را در پوشه‌ای تازه اجرا کنید. برای بارگیری اولیه اینترنت لازم است.

```sh
python -m pip install -r requirements.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m playwright install chromium
python -m webextract demo --out runs/sample
```

**3.** در پوشهٔ نمونه سه رکورد یکتا خواهید داشت. برای انتخاب دیداری، برنامهٔ دسکتاپ را باز کنید. برای ادامهٔ کارِ قطع‌شده، تعریف پروژه و مسیر خروجی را تغییر ندهید.

```sh
python -m webextract.gui
python -m webextract run project.json --out runs/job --resume
```

از محدودیت دسترسی یا robots عبور نکنید. پشتیبان‌ها رمزگذاری نشده‌اند. ارسال داده به مدل خارجی به رضایت صریح نیاز دارد. نسخهٔ ویندوز هنوز تأیید نشده است.

> [!WARNING]
> ⚠️ **سلب مسئولیت و شرایط بهره‌برداری تجاری:**
> این پروژه یک ابتکار مستقل و شخصی است که صرفاً با اهداف آموزشی، علمی و پژوهشی (Research & Academic Purposes) توسعه یافته است. هرگونه بهره‌برداری تجاری، بازتولید صنعتی یا به‌کارگیری در سامانه‌های انتفاعی منوط به اخذ مجوز رسمی، صریح و مکتوب از ناشر و صاحب منابع اصلی این پروژه است. توسعه‌دهنده هیچ‌گونه مسئولیتی در قبال استفاده‌های خارج از اهداف پژوهشی یا تجاری‌سازی غیرمجاز نمی‌پذیرد.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
