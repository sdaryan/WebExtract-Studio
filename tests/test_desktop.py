import asyncio
import csv
from dataclasses import replace
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep
import unittest
from unittest.mock import patch

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtCore import Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QFileDialog, QPushButton, QSpinBox, QComboBox
from playwright.async_api import async_playwright

from webextract import selection
from webextract.demo import site
from webextract.gui import Window
from webextract.library import Library
from webextract.model import Stop


class Picker(unittest.IsolatedAsyncioTestCase):
    async def test_picker_keyboard_and_ambiguity(self):
        project = selection.draft('https://example.org/')
        html = b'<table>' + b'<tr><td>x</td><td><a href="/a">y</a></td></tr>' * 2 + b'</table>'
        async with async_playwright() as pw:
            browser = await pw.chromium.launch()
            try:
                page = await selection.snapshot(browser, (project.start_url, 'text/html', html), True)
                task = asyncio.create_task(selection.pick(page, project, {'ambiguous': 'مبهم'}))
                await page.locator('wes-picker').wait_for(state='attached')
                await page.locator('td').first.press('Enter')
                await page.locator('td').first.press('Enter')
                self.assertEqual(await page.locator('wes-picker [role=status]').inner_text(), 'مبهم')
                await page.keyboard.press('Escape')
                with self.assertRaisesRegex(Stop, 'user_cancelled'):
                    await asyncio.wait_for(task, 3)
            finally:
                await browser.close()

    async def test_preview_rejects_ambiguous_empty_and_scripts(self):
        project = selection.draft('https://example.org/')
        doc = (project.start_url, 'text/html', b'<body><script>document.body.remove()</script>'
               b'<article><a>one</a><a>two</a></article>')
        async with async_playwright() as pw:
            browser = await pw.chromium.launch()
            try:
                page = await selection.snapshot(browser, doc, True)
                for row, code in [('article', 'ambiguous'), ('tr', 'no_rows'), ('[', 'bad_selector')]:
                    with self.assertRaisesRegex(Stop, code):
                        await selection.samples(page, replace(project, row=row))
                blank = await selection.snapshot(browser, (*doc[:2], b'<p>Only one</p>'), True)
                with self.assertRaisesRegex(Stop, 'unsupported'):
                    await asyncio.wait_for(selection.pick(blank, project, {}), 5)
            finally:
                await browser.close()


class Desktop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.server = self.enterContext(site())
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.lib = Library(self.root)
        self.addCleanup(self.lib.db.close)
        self.w = Window(self.lib, self.server.url + '/one')
        self.w.show()
        self.app.processEvents()

    def tearDown(self):
        self.w.close()
        self.wait()

    def wait(self):
        end = monotonic() + 30
        while self.w.worker and monotonic() < end:
            self.app.processEvents()
            sleep(.01)
        self.assertIsNone(self.w.worker, self.w.status.text())

    def test_keyboard_and_validation(self):
        w = self.w
        self.assertEqual(w.layoutDirection(), Qt.RightToLeft)
        self.assertEqual(w.url.layoutDirection(), Qt.LeftToRight)
        self.assertTrue(w.url.accessibleName())
        QTest.keyClick(w.new, Qt.Key_Tab)
        self.assertTrue(w.demo.hasFocus())
        w.new.click()
        self.assertTrue(w.url.hasFocus())
        w.url.setText('file:///tmp/page')
        QTest.keyClick(w.url, Qt.Key_Return)
        self.assertIn('معتبر', w.status.text())
        self.assertFalse(w.start.isEnabled())
        self.assertIn('خالی', w.message('no_rows'))
        self.assertIn('مبهم', w.message('ambiguous'))

    def test_local_clicks_to_csv_and_restore(self):
        w = self.w
        original, picker = selection.preview, selection.pick
        async def headless(project, labels):
            return await original(project, labels, headless=True)

        async def interact(page, project, labels):
            task = asyncio.create_task(picker(page, project, labels))
            await page.locator('wes-picker').wait_for(state='attached')
            await page.locator('td').first.click()
            await page.locator('a').first.click()
            await page.locator('a').first.click()
            await page.locator('wes-picker #done').click()
            return await asyncio.wait_for(task, 4)

        with patch.object(selection, 'preview', headless), patch.object(selection, 'pick', interact):
            w.demo.click()
            self.wait()
        self.assertEqual((w.table.rowCount(), w.table.columnCount()), (2, 2), w.status.text())
        self.assertEqual(w.table.item(0, 0).text(), 'سیب')
        self.assertEqual(w.table.item(0, 1).text(), self.server.url + '/item/A')
        self.assertFalse(w.start.isEnabled())
        w.confirm.click()
        w.start.click()
        ticks = []
        QTimer.singleShot(50, lambda: ticks.append(w.cancel.isEnabled()))
        self.wait()
        self.assertEqual(ticks, [True])
        self.assertTrue(w.csv.isEnabled(), w.status.text())
        dest = self.root / 'داده.csv'
        with patch.object(QFileDialog, 'getSaveFileName', return_value=(str(dest), 'CSV')):
            w.csv.click()
        with dest.open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(rows[0]['text_1'], 'سیب')
        self.assertEqual(rows[0]['link_2'], self.server.url + '/item/A')
        self.assertEqual(len(rows), 4)
        self.assertEqual(self.lib.last_event(w.folder.name)[1].new, 4)
        self.assertNotIn('/item/A', self.server.hits)
        w.url.setText('https://example.org')
        self.assertFalse(w.start.isEnabled())
        w.restore(1)
        self.wait()
        w.confirm.click()
        self.assertEqual(len(self.lib.projects()), 1)
        self.assertEqual(self.lib.load(w.key, 'http://127.0.0.1:9999/one').start_url,
                         'http://127.0.0.1:9999/one')

    def test_close_during_selection(self):
        self.w.demo.click()
        self.w.close()
        self.wait()
        self.assertFalse(self.w.isVisible())
        self.assertEqual(self.lib.history(), [])
        self.assertIn('لغو', self.w.status.text())

    def test_schedule_dialog_and_dispatch(self):
        from webextract.demo import example
        from webextract.model import Project
        from time import time
        w = self.w
        w.project = replace(Project.parse(example(self.server.url)), max_pages=1)
        w.save()
        def fill():
            dlg = self.app.activeModalWidget()
            dlg.findChild(QSpinBox).setValue(10)
            buttons = dlg.findChildren(QPushButton)
            for title in ['ثبت زمان‌بندی','غیرفعال','فعال','لغو برنامه']:
                next(b for b in buttons if b.text()==title).click()
            dlg.accept()
        QTimer.singleShot(25, fill)
        w.plans.click()
        self.assertEqual(w.queue.rows()[0][3:5], (600,'cancelled'))
        w.queue.add(w.key,int(time()))
        w.tick()
        self.wait()
        self.assertEqual(w.queue.rows()[0][-1],'completed')
        self.assertTrue(w.excel.isEnabled())
        self.assertTrue(w.jsonl.isEnabled())
        self.assertFalse(w.resume.isEnabled())
        w.recheck.click()
        self.wait()
        self.assertEqual(w.table.rowCount(),2)
        def numeric():
            dlg = self.app.activeModalWidget()
            dlg.findChild(QComboBox).setCurrentIndex(2)
            dlg.accept()
        QTimer.singleShot(25,numeric)
        w.transform.click()
        self.wait()
        self.assertIn('ناسازگار',w.table.item(0,0).text())

    def test_resume_from_history(self):
        from webextract.demo import example
        from webextract.model import Project
        w = self.w
        w.project = Project.parse(example(self.server.url))
        w.save()
        w.start.click()
        w.worker.progress.connect(lambda event: w.stop() if event.state=='page' else None)
        self.wait()
        self.assertTrue(w.resume.isEnabled())
        self.assertEqual(self.lib.last_event(w.folder.name)[1].pages,1)
        w.resume.click()
        self.wait()
        self.assertEqual(len(self.lib.history()),1)
        self.assertEqual(self.lib.last_event(w.folder.name)[1].new,3)
        self.assertEqual(self.server.hits['/one'],1)

    def test_cancel_worker(self):
        w = self.w
        w.project = selection.draft(w.demo_url)
        w.save()
        w.start.click()
        QTimer.singleShot(100, w.cancel.click)
        self.wait()
        self.assertIn('لغو', w.status.text())
        self.assertFalse(w.csv.isEnabled())
        self.assertTrue(w.start.isEnabled())
        self.assertEqual(self.lib.last_event(w.folder.name)[1].state, 'cancelled')
