# src — سورس نصب‌شونده

[نقشه](../AGENTS.md) · [قرارداد بسته](webextract/README.md)

کشف بسته از [pyproject.toml](../pyproject.toml) شروع می‌شود. `webextract` و `python -m webextract` به `cli.main` می‌رسند. بعد از تغییر نقاط ورود نصب editable را تجدید و هر دو `--help` را از ریشه کنترل کنید. وابستگی جدید باید هم در metadata و هم در [قفل](../requirements.lock) منعکس شود. آزمون یا دادهٔ اجرا را در بسته نگذارید.
