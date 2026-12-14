from pathlib import Path
import json
import sys
from PySide6.QtCore import QLibraryInfo

here = Path(SPECPATH)
qt = Path(QLibraryInfo.path(QLibraryInfo.TranslationsPath))
assets = [(str(here.parent/'src/webextract/picker.js'), 'webextract'),
          (str(qt/'qtbase_fa.qm'), 'PySide6/translations' if sys.platform == 'win32' else 'PySide6/Qt/translations')]
a = Analysis([str(here/'desktop.py')], pathex=[str(here.parent/'src')], datas=assets,
             hiddenimports=['playwright.async_api'], excludes=['tkinter'])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='WebExtractStudio', console=False, upx=False)
app = COLLECT(exe, a.binaries, a.datas, name='WebExtractStudio', upx=False)
# Export only the dependency graph from this build, never a scan of the working tree.
names = [(Path(name) if kind == 'EXECUTABLE' else Path('_internal') / name).as_posix()
         for name, _, kind in app.toc]
Path(DISTPATH, 'frozen.json').write_text(json.dumps(sorted(names)), encoding='utf8')
