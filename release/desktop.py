"""Windowed entry point. No reliance on a global Node, browser cache or console."""
import asyncio
import os
from pathlib import Path
import sys


def launch():
    root = Path(sys.executable).parent
    os.environ['PLAYWRIGHT_BROWSERS_PATH'] = str(root / 'browsers')
    os.environ.pop('PLAYWRIGHT_NODEJS_PATH', None)
    from webextract.gui import main
    if len(sys.argv) == 3 and sys.argv[1] == '--smoke':
        from PySide6.QtCore import QTranslator, QLibraryInfo
        from PySide6.QtWidgets import QApplication
        from webextract import selection
        from webextract.demo import example, site
        from webextract.model import Project
        from webextract.engine import run
        app = QApplication([])
        translation = QTranslator(app)
        if not translation.load('qtbase_fa', QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
            return 3
        if not Path(selection.__file__).with_name('picker.js').is_file():
            return 4
        with site() as server:
            project = Project.parse(example(server.url))
            result = asyncio.run(run(project, Path(sys.argv[2]), demo=True))
        return 0 if (result.state, result.pages, result.new) == ('completed', 2, 3) else 5
    return main()


if __name__ == '__main__':
    raise SystemExit(launch())
