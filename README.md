# WebExtract Studio 1.0.0

![Animated pipeline](docs/assets/flow.gif) [![CI configured](https://img.shields.io/badge/CI-configured-46556b?logo=githubactions)](.github/workflows/ci.yml) [![License](https://img.shields.io/badge/license-research_only-e29a35)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.11–3.13-3572A5?logo=python) ![Languages](https://img.shields.io/badge/guides-10_translations-087f75) [![npx](https://img.shields.io/badge/npx-local_launcher-bb3030?logo=npm)](bin/README.md) [![AI](https://img.shields.io/badge/AI-opt--in-6554ab)](ai_plugins/README.md)

[فارسی](docs/i18n/README.fa.md) · [简体中文](docs/i18n/README.zh.md) · [Español](docs/i18n/README.es.md) · [العربية](docs/i18n/README.ar.md) · [Русский](docs/i18n/README.ru.md) · [Français](docs/i18n/README.fr.md) · [Deutsch](docs/i18n/README.de.md) · [日本語](docs/i18n/README.ja.md) · [Português](docs/i18n/README.pt.md) · [हिन्दी](docs/i18n/README.hi.md)

Persian desktop tool for extracting authorized static HTML tables and lists. **Local candidate, not Windows-certified.** The Source ZIP and Python wheel are developer artifacts, not the Windows portable application. No public release or signing has been performed.

## What you can do

- Select repeated rows, preview fields and confirm a project in the Persian desktop UI.
- Apply transformations, respect host and robots restrictions, deduplicate records and resume from SQLite page checkpoints.
- Schedule local runs, back up projects and export XLSX, CSV and JSONL. Optional model labeling runs separately on an existing export.

![Processing steps, not a performance recording](docs/assets/schematic-demo.gif)

## Download and run from source

**Windows source shortcut:** Install 64-bit Python 3.11–3.13, extract the trusted Source ZIP, then double-click [run.bat](run.bat) beside `pyproject.toml`. It checks the local environment and installs missing prerequisites, including Chromium, as needed. First setup needs internet access. Windows acceptance is pending. [راهنمای اجرای ویندوز و رفع خطا](START-HERE.fa.md)

For manual setup instead:

1. From the trusted repository choose **Code → Download ZIP**, extract it, then open the project root. Check [release notes](RELEASE.md) for binary availability. Do not run an unverified package with the same name.
2. Use CPython 3.11 with pip and venv (metadata allows 3.11–3.13). Create `python -m venv .venv`. Activate with `source .venv/bin/activate` on Unix or `.\.venv\Scripts\Activate.ps1` in PowerShell. The GUI needs a display and Qt runtime libraries. Linux may require Playwright system libraries; consult the [browser guide](https://playwright.dev/python/docs/browsers).
3. Install from the root; the initial browser and package downloads need network access.

```sh
python -m pip install -r requirements.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m playwright install chromium
python -m webextract demo --out runs/sample
```

Expect `completed`, two pages and three unique SKUs. Check `records.xlsx`, `records.csv` and `records.jsonl` in `runs/sample`. Choose a new directory for another demo.

### CLI and GUI

```sh
python -m webextract.gui
python -m webextract run --help
python -m webextract run project.json --out runs/job --interval 2 --retries 1
# Only after interruption, with the original project and directory:
python -m webextract run project.json --out runs/job --resume
```

Use a trusted v1 project ([example](README.fa.md), [schema](src/webextract/model.py)). The CLI does not coordinate with the desktop queue. A host allowlist is not network isolation.

### Node launcher

With Node ≥20, npm and CPython 3.11 available, run `npx . demo --out runs/node-demo` from this checkout. No manual Python package install: the launcher creates a per-user environment and downloads pinned dependencies and Headless Shell on first use. Set `WES_PYTHON` to the interpreter path if needed. System libraries remain a prerequisite. [Cache and recovery](bin/README.md).

`npx webextract-studio` is the intended **post-publication** help command; registry ownership and publication have not been established. Do not fetch an unrelated name. `mpx` is not a standard npm runner. For this repository only, put its trusted `bin/` on PATH in a POSIX shell (`export PATH="$PWD/bin:$PATH"`), then run `mpx webextract-studio demo --out runs/local-demo`. Cross-platform equivalent: `node bin/mpx webextract-studio --help`. No global `mpx` command is installed.

## Architecture and AI plugins

![Authorized input through offline DOM and SQLite to exports, then optional model labeling](docs/assets/architecture.svg)

From the source root, with a local Ollama model already installed, replace `MODEL_ID` and run:

```sh
python -m ai_plugins runs/sample/records.jsonl runs/labels.jsonl --field title --model MODEL_ID
```

Copy [example_plugin.py](ai_plugins/example_plugin.py) into `ai_plugins/my_label.py`, implement `enrich(value, ask)` returning a short string and add `--plugin my_label`. Plugins execute trusted Python, not sandboxed code. The built-in example sends only the selected field plus instructions. Models never control the crawler. See [providers and consent](ai_plugins/README.md) for Ollama, local Hugging Face TGI, OpenAI and Claude. Cloud calls require `--allow-remote` and a session key. Never send secrets or restricted data.

## Benchmark and roadmap

[Historical Linux benchmark](docs/PROJECT_STATUS.md): one run per method, six synthetic pages, 9,000 unique records. Buffered export took 4.318 s with 8.374 MiB peak Python allocation during export; streaming took 3.536 s with 0.810 MiB. Not a Windows benchmark, total memory measurement or throughput guarantee. Reproduce with `python tests/bench.py buffered` and `python tests/bench.py stream` on Linux.

Next: verify rights and the Windows build, complete offline clean-VM acceptance, then decide signing and publication. Test live AI providers only with authorized synthetic data. The CI badge denotes configuration, not a passing hosted build.

[Changes](CHANGELOG.md) · [Contribute](CONTRIBUTING.md) · [Security](SECURITY.md) · [Notices](THIRD_PARTY.md) · [Developer map](AGENTS.md) · [راهنمای تفصیلی](README.fa.md)

## Windows 11 x64: intended installation

Use a trusted build and compare its hashes against `checksums.sha256`. Run `WebExtract-Studio-1.0.0-Windows-x64-Setup.exe` as the current user, then open WebExtract Studio from Start or the desktop. Alternatively extract **all** of `WebExtract-Studio-1.0.0-Windows-x64-Portable.zip` to a short path and double-click `WebExtractStudio.exe`. Do not move it away from `_internal` and `browsers`.

The design bundles Python, Qt, Node, Chrome for Testing and Headless Shell: no user Python, command line, Office or Internet should be needed for installation or the built-in demo. Offline Windows operation still needs testing. External pages require network access. Source builds download dependencies and browsers.

Both forms store projects, local settings, history and runs in `%LOCALAPPDATA%\WebExtractStudio`, not in the program directory. Close the app and back up first. Remove installed copies via Settings → Apps → Installed apps. No (default) and silent uninstall retain data. Yes removes the shared local data, including data used by the portable copy. Removing only the extracted directory leaves user data intact. Exports elsewhere are not removed.

## Try the local demo, then create a project

1. Click «آزمایش با دادهٔ محلی». In the browser click A to select repeated rows, then click «سیب» twice to add its text and link. Click «نمایش نمونه».
2. Check two rows and both columns. The first column is the duplicate key. Click «تأیید و ذخیرهٔ پروژه» then «اجرای استخراج». With the text key expect four distinct texts from two pages. Click Excel or CSV to save, or open the output folder. Scheduling operates only while the desktop app is open.
3. For your own permitted page choose «پروژهٔ جدید», enter its full URL without secrets, and select «انتخاب داده در مرورگر». Repeat the selection steps. Custom GUI projects use one page. Do not circumvent access restrictions. Backups are not encrypted.

[Real preview](docs/UI.png) · [Selection to Excel, short GIF](docs/Demo.gif). Automated Linux Qt offscreen and headless browser frames, not a Windows desktop recording. The native file dialog was replaced by a temporary destination.

## Troubleshooting

- No browser or missing DLL: check hashes and re-extract everything; do not disable OS protections. Check write access to local data, loopback access to `127.0.0.1` and whether another copy is open.
- No match: use two or more similar sibling rows with exactly one matching field per row. The offline snapshot does not run page JS or load external CSS. Login, AJAX, nested frames and irregular tables are unsupported. Stop on access denial, CAPTCHA or robots restrictions.
- Cannot save: close Excel and choose a writable path. After interruption use history to resume the unchanged project from the last committed page.

## Build from the Source ZIP

Use a clean Windows 11 x64 build machine, CPython 3.11.9 x64 with launcher, and Inno Setup 6.4.3. From the extracted root:

```powershell
powershell -NoProfile -File .\release\build.ps1 -Iscc 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'
powershell -NoProfile -File .\release\check.ps1 -Dist .\dist
```

See [release instructions](release/README.md) for clean-machine acceptance and [project status](docs/PROJECT_STATUS.md) for the evidence available in the source tree. For development use a Python 3.11 virtual environment: `python -m pip install -r requirements.lock`, `python -m pip install --no-build-isolation --no-deps -e .`, `python -m playwright install chromium`, then `python -m webextract.gui` or `python -m webextract demo --out runs/new-demo`. Use a fresh output directory. The CLI fixture uses SKU keys and produces three unique rows, unlike the GUI example.

> [!WARNING]
> ⚠️ **سلب مسئولیت و شرایط بهره‌برداری تجاری:**
> این پروژه یک ابتکار مستقل و شخصی است که صرفاً با اهداف آموزشی، علمی و پژوهشی (Research & Academic Purposes) توسعه یافته است. هرگونه بهره‌برداری تجاری، بازتولید صنعتی یا به‌کارگیری در سامانه‌های انتفاعی منوط به اخذ مجوز رسمی، صریح و مکتوب از ناشر و صاحب منابع اصلی این پروژه است. توسعه‌دهنده هیچ‌گونه مسئولیتی در قبال استفاده‌های خارج از اهداف پژوهشی یا تجاری‌سازی غیرمجاز نمی‌پذیرد.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
