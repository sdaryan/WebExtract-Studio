@echo off
setlocal EnableExtensions DisableDelayedExpansion
title WebExtract Studio 1.0.0
set "PYTHONHOME="
set "PYTHONPATH="
set "VP=.venv\Scripts\python.exe"
pushd "%~dp0" || goto patherror
if not exist "requirements.lock" goto misplaced
if not exist "pyproject.toml" goto misplaced
if not exist "src\webextract\gui.py" goto misplaced
if exist "%VP%" goto check
if exist ".venv" goto broken
echo Creating a local Python environment...
for %%V in (3.11 3.12 3.13) do (
    py -%%V -I -c "import sys; sys.exit(sys.maxsize.bit_length()!=63)" >nul 2>&1 && (
        py -%%V -I -m venv .venv || goto broken
        goto check
    )
)
python -I -c "import sys; sys.exit(not (11 <= sys.version_info.minor <= 13 and sys.version_info.major == 3 and sys.maxsize.bit_length()==63))" >nul 2>&1 || goto missing
python -I -m venv .venv || goto broken

:check
"%VP%" -I -c "import sys; sys.exit(not ((3,11) <= sys.version_info < (3,14) and sys.prefix != sys.base_prefix and sys.maxsize.bit_length()==63))" || goto broken
echo Checking WebExtract Studio...
"%VP%" -I -c "from pathlib import Path; import webextract.gui as g, playwright, xlsxwriter, protego; import sys; sys.exit(Path(g.__file__).resolve()!=Path('src/webextract/gui.py').resolve())" >nul 2>&1 && goto browser
echo Installing project dependencies. Internet access may be required.
"%VP%" -I -m pip install -r requirements.lock || goto installerror
"%VP%" -I -m pip install --no-build-isolation --no-deps -e . || goto installerror

:browser
set "WEBEXTRACT_BROWSER_CHANNEL="
"%VP%" -I -c "from pathlib import Path; from playwright.sync_api import sync_playwright; p=sync_playwright().start(); Path(p.chromium.executable_path).stat(); b=p.chromium.launch(timeout=15000); b.close(); p.stop()" >nul 2>&1 && goto launch
for %%B in (msedge chrome) do (
    echo Checking installed browser: %%B...
    "%VP%" -I -c "from playwright.sync_api import sync_playwright; p=sync_playwright().start(); b=p.chromium.launch(channel='%%B',timeout=15000); b.close(); p.stop()" >nul 2>&1 && (
        set "WEBEXTRACT_BROWSER_CHANNEL=%%B"
        echo Using installed browser: %%B. Skipping Chromium download.
        goto launch
    )
)

:chromium
echo Installing Chromium for Playwright...
"%VP%" -I -m playwright install chromium || goto browsererror

:launch
echo Starting WebExtract Studio...
"%VP%" -m webextract.gui
set "RC=%errorlevel%"
if not "%RC%"=="0" (
    echo WebExtract Studio exited with code %RC%. Review the error above.
    pause
)
popd
exit /b %RC%

:misplaced
echo Extract the source ZIP first. Place run.bat next to pyproject.toml and requirements.lock.
goto fail
:missing
echo Install 64-bit Python 3.11, 3.12 or 3.13 with the Python launcher, then retry.
goto fail
:broken
echo Cannot use .venv. Check Python and folder permissions. No environment was deleted.
goto fail
:installerror
echo Python installation failed. Review the pip error above. Do not bypass hash checks.
goto fail
:browsererror
echo Chromium setup failed. For HTTP 403, check Edge or Chrome and see START-HERE.fa.md.
:fail
popd
:patherror
echo WebExtract Studio could not start.
pause
exit /b 1
