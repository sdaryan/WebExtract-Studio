# نقشهٔ توسعه — WebExtract Studio

## مسیرهای انتشار و افزونه‌ها — 1.0.0

- [ورودی Node](bin/README.md) ← `npm test` و کنترل `npm pack`. [افزونهٔ اختیاری](ai_plugins/README.md) فقط روی خروجی و با رضایت؛ شاهد: [آزمون قراردادها](tests/test_repository.py).
- [ترجمه‌ها](docs/i18n/README.md) و [دارایی‌ها](docs/assets/README.md) ← [ابزارها](tools/README.md). راهنمای پوشهٔ مخفی [GitHub](.github/GUIDE.md) عمداً README نام ندارد تا بر راهنمای اصلی مقدم نشود. راهنمای قالب‌های issue نیز همان‌جاست.
- [گردش‌کارها](.github/workflows/README.md) و [متون مجوز](release/licenses/README.md) ← [دروازهٔ انتشار](RELEASE.md). حق انتشار بسته‌های فروشندگان را فرض نکنید.

پیش از تغییر [دامنه و قرارداد](docs/PROJECT_STATUS.md) و [راهنمای نصب](README.md) را بخوانید. این پروژه مستقل است. هیچ وابستگی به فایل یا حافظهٔ پروژه‌های دیگر ندارد.

- ساخت 1.0.0: [راهنمای ویندوز](release/README.md) ← [سازنده](release/build.py) و [کنترل بسته](release/verify.py) ← [آزمون انتشار](tests/test_release.py). ساخت محلی، بدون انتشار؛ وضعیت Windows را از آزمون Linux نتیجه نگیرید.
- رابط فارسی: [پنجره](src/webextract/gui.py) ← [worker](src/webextract/worker.py) ← [انتخاب](src/webextract/selection.py) و [ابزار کلیک](src/webextract/picker.js) یا `engine.run` ← [فهرست محلی](src/webextract/library.py). شاهد: [تست دسکتاپ](tests/test_desktop.py). برای تحویل، آزمون دستی وضعیت پروژه را نیز بررسی کنید.
- فاز ۳: [کنترل‌های جانبی](src/webextract/actions.py) ← [صف](src/webextract/schedule.py)، [تبدیل](src/webextract/rules.py)، [پشتیبان](src/webextract/backup.py)؛ [آزمون قطع واقعی و بازگردانی](tests/test_phase3.py) و [سنجش](tests/bench.py).
- مدل و رویدادها: [بسته](src/README.md) ← [مدل](src/webextract/model.py) ← تست Validation.
- سیاست HTTP و کلیک: [راهنمای موتور](src/webextract/README.md) ← [شبکه](src/webextract/network.py) و [مرورگر](src/webextract/browser.py) ← تست redirect، robots، captcha و retry.
- ذخیره و تحویل: [موتور](src/webextract/engine.py) ← [ذخیره](src/webextract/storage.py) و [صادرات](src/webextract/output.py) ← تست تطبیق CSV/JSONL و لغو.
- [آزمون‌ها](tests/README.md) فقط محلی‌اند. در PR، تست شکست قبل و موفقیت بعد را با شاهد ثبت کنید. محدودیت‌های دسترسی یا robots را برای سبز کردن تست حذف نکنید. کد GUI وارد موتور نشود. دادهٔ اجرا، محیط و لاگ خام را تحویل ندهید.
- [مستندات](docs/README.md): سوابق مشابه را به‌روز کنید، نه اینکه بدون شاهد رخداد یا تصمیم جدید بسازید.
