# WebExtract Studio 1.0.0 · العربية

[English](../../README.md) · [LICENSE](../../LICENSE) · [AI](../../ai_plugins/README.md)

## استخراج البيانات من الصفحات المصرّح بها

حدّد الصفوف المتكررة في جداول HTML الثابتة أو قوائمها عبر واجهة فارسية. عاين الحقول وصدّرها إلى Excel أو CSV أو JSONL. يحفظ SQLite التقدّم بعد كل صفحة ويمنع التكرار. تعمل الجدولة ما دام التطبيق مفتوحًا فقط.

## التثبيت والتجربة

**1.** نزّل الشيفرة من مستودع موثوق وفكّ الضغط. أنشئ بيئة افتراضية باستخدام Python 3.11 من المجلد الرئيسي.

```sh
python -m venv .venv
```

**2.** Linux / macOS: `source .venv/bin/activate` · Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

فعّل البيئة وثبّت الاعتماديات بالإصدارات المحددة والمتصفّح. يتطلّب التنزيل الأول اتصالًا بالإنترنت. اختر مجلدًا غير موجود للتجربة المحلية.

```sh
python -m pip install -r requirements.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m playwright install chromium
python -m webextract demo --out runs/sample
```

**3.** تنتج التجربة ثلاثة سجلات فريدة. يفتح الأمر الأول الواجهة، أما الثاني فلا يُستخدم إلا لاستئناف مهمة متوقفة بالمشروع ومجلد الإخراج نفسيهما.

```sh
python -m webextract.gui
python -m webextract run project.json --out runs/job --resume
```

احترم قيود الوصول وقواعد robots. النسخ الاحتياطية غير مشفّرة. يلزم إذن صريح لإرسال البيانات إلى نماذج خارجية. لم يُعتمد إصدار Windows بعد.

> [!WARNING]
> ⚠️ **إخلاء المسؤولية وشروط الاستخدام التجاري:**
> هذا المشروع مبادرة شخصية مستقلة طُوّرت لأغراض تعليمية وعلمية وبحثية حصرًا. يتطلّب أي استغلال تجاري أو استنساخ صناعي أو استخدام في أنظمة ربحية إذنًا كتابيًا صريحًا ومسبقًا من الناشر الأصلي ومالك المصادر. لا يتحمّل المطوّر مسؤولية الاستخدام خارج نطاق البحث أو التسويق غير المصرّح به.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
