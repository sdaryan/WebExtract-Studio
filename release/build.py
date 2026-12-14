"""Windows only; invoke through build.ps1 from a trusted source tree."""
import importlib.metadata as meta
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tomllib
from verify import archive, inventory, report, verify_demo

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'WebExtract-Studio-1.0.0-Windows-x64-'
APP = 'WebExtractStudio.exe'
BROWSERS = {'chromium-1243': 'chrome-win64/chrome.exe',
            'chromium_headless_shell-1243': 'chrome-headless-shell-win64/chrome-headless-shell.exe'}


def run(*command, **opts):
    subprocess.run(command, check=True, **opts)


def notices(folder):
    names = []
    for title in ('LGPL-3', 'GPL-3'):
        name = 'licenses/' + title
        (folder/name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT/'release'/name, folder/name)
        names.append(name)
    for package in ('playwright', 'pyee', 'greenlet', 'typing_extensions', 'protego',
                    'PySide6-Essentials', 'shiboken6', 'XlsxWriter', 'pyinstaller'):
        dist = meta.distribution(package)
        for item in dist.files or []:
            if item.name.lower().startswith(('license', 'copying', 'notice', 'thirdpartynotices')):
                name = 'licenses/' + package + '/' + str(len(names)) + '-' + item.name
                (folder/name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(dist.locate_file(item), folder/name)
                names.append(name)
    shutil.copyfile(Path(sys.base_prefix)/'LICENSE.txt', folder/'licenses/Python.txt')
    return names + ['licenses/Python.txt']


def main(work, compiler):
    if (sys.platform != 'win32' or platform.machine().lower() != 'amd64' or
            sys.maxsize < 2**32 or sys.version_info[:3] != (3, 11, 9)):
        raise SystemExit('Use CPython 3.11.9 x64 on Windows')
    if tomllib.loads((ROOT/'pyproject.toml').read_text('utf8'))['project']['version'] != '1.0.0':
        raise ValueError('update release pins')
    os.chdir(ROOT)
    dist = ROOT/'dist'
    dist.mkdir(exist_ok=True)
    output = [PREFIX+'Portable.zip', PREFIX+'Setup.exe', 'checksums.sha256']
    if any((dist/name).exists() for name in output):
        raise FileExistsError('Archive previous Windows artifacts before building')
    for key in list(os.environ):
        if key.startswith(('PLAYWRIGHT_', 'QT_', 'PYTHON')):
            del os.environ[key]
    cache = work/'browser-cache'
    os.environ.update(PLAYWRIGHT_BROWSERS_PATH=str(cache), PYTHONPATH=str(ROOT/'src'),
                      PYTHONNOUSERSITE='1', PYTHONUTF8='1', PYTHONHASHSEED='0', PYTHONDONTWRITEBYTECODE='1')
    py = sys.executable
    run(py, '-m', 'playwright', 'install', 'chromium')
    for directory, exe in BROWSERS.items():
        if not (cache/directory/exe).is_file():
            raise FileNotFoundError(exe)
    run(py, '-m', 'unittest', 'discover', '-s', 'tests', '-v',
        env=dict(os.environ, QT_QPA_PLATFORM='offscreen'))
    frozen = work/'frozen'
    run(py, '-m', 'PyInstaller', '--clean', '--distpath', frozen, '--workpath', work/'obj', 'release/studio.spec')
    folder = frozen/'WebExtractStudio'
    names = json.loads((frozen/'frozen.json').read_text('utf8'))
    for required in (APP, '_internal/webextract/picker.js', '_internal/playwright/driver/node.exe',
                     '_internal/playwright/driver/package/cli.js', '_internal/PySide6/translations/qtbase_fa.qm',
                     '_internal/PySide6/plugins/platforms/qwindows.dll'):
        if required not in names:
            raise FileNotFoundError(required)
    # Only the two fresh vendor payloads, not browser cache metadata or external profiles.
    for directory, exe in BROWSERS.items():
        tree = cache/directory/Path(exe).parent
        allowed = [p.relative_to(cache).as_posix() for p in tree.rglob('*') if p.is_file()]
        inventory(cache, allowed)
        for path in allowed:
            name = 'browsers/' + path
            (folder/name).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(cache/path, folder/name)
            names.append(name)
    for name in ['LICENSE', 'THIRD_PARTY.md', 'RELEASE.md', 'README.md', 'README.fa.md', 'CHANGELOG.md',
                 'docs/UI.png', 'docs/Demo.gif', 'docs/assets/architecture.svg', 'docs/assets/schematic-demo.gif',
                 'docs/assets/flow.gif', *[f'docs/i18n/README.{lang}.md' for lang in 'fa zh es ar ru fr de ja pt hi'.split()]]:
        (folder/name).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(ROOT/name, folder/name)
        names.append(name)
    names.extend(notices(folder))
    payload = inventory(folder, names)
    files = 'manifest.sha256'
    (folder/files).write_text(''.join(f'{h}  {n}\n' for n,h in payload.items()), encoding='utf8')
    names.append(files)
    extracted = work/'portable'
    archive(folder, names, work/output[0], extracted)
    # Compile the verified files, not the working directory. Use one explicit entry per file.
    entries = []
    for name in sorted(names):
        parent = Path(name).parent
        dest = '{app}' if parent == Path('.') else '{app}\\' + str(parent)
        entries.append(f'Source: "portable\\{Path(name)}"; DestDir: "{dest}"; Flags: ignoreversion')
    (work/'payload.iss').write_text('\n'.join(entries)+'\n', encoding='utf-8-sig')
    shutil.copyfile(ROOT/'release/setup.iss', work/'setup.iss')
    run(compiler, '/O'+str(work), work/'setup.iss', cwd=work)
    with (work/output[1]).open('rb') as obj:
        if obj.read(2) != b'MZ':
            raise ValueError('setup not PE')
    del os.environ['PLAYWRIGHT_BROWSERS_PATH'], os.environ['PYTHONPATH']
    run(extracted/APP, '--smoke', work/'demo', cwd=work, timeout=150)
    verify_demo(work/'demo')
    report([work/n for n in output[:2]], work/output[2])
    for name in output:
        shutil.copyfile(work/name, dist/name)
    run('powershell.exe', '-NoProfile', '-File', ROOT/'release/check.ps1', '-Dist', dist)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
