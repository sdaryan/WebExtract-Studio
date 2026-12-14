from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from release.verify import archive, check_names, inventory, report


class Release(unittest.TestCase):
    def test_exclude_unlisted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'UI.txt').write_text('آزمایش', encoding='utf8')
            (root/'records.csv').write_text('synthetic')
            result = root/'test.zip'
            archive(root, ['UI.txt'], result, root/'unpacked')
            with ZipFile(result) as z:
                self.assertEqual(z.namelist(), ['UI.txt'])
            report([result], root/'test.sha256')
            self.assertIn('  test.zip', (root/'test.sha256').read_text())

    def test_reject_paths(self):
        for name in ['../x', '/abs', 'C:/a', 'a\\b', 'a/.git/config', 'browser/Cookies',
                     'a/passwords/b', 'app/.env', 'a/History', 'a.db', 'x/key.pem', 'log.log',
                     'a/venv/z', 'records.xlsx', 'runs/b.txt', 'path:ads', 'con.txt']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_names([name])
        with self.assertRaises(ValueError):
            check_names(['App.exe', 'app.EXE'])

    def test_only_exact_repository_metadata_in_source(self):
        check_names(['.env.example', '.github/workflows/ci.yml'], source=True)
        for name in ('.env', '.env.example.private', '.github/.env', '.github/workflows/../secrets'):
            with self.assertRaises(ValueError):
                check_names([name], source=True)
        with self.assertRaises(ValueError):
            check_names(['.env.example'])

    def test_reject_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'a').touch()
            try:
                (root/'link').symlink_to(root/'a')
            except OSError:
                self.skipTest('symlinks unavailable')
            with self.assertRaises(ValueError):
                inventory(root, ['link'])
