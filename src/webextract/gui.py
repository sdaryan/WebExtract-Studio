"""Persian desktop entry point: python -m webextract.gui"""
from dataclasses import replace
import json
from pathlib import Path
import shutil
import sqlite3
import sys

from PySide6.QtCore import Qt, QUrl, QStandardPaths, Slot, QLockFile, QTranslator, QLibraryInfo
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QApplication, QComboBox, QDialog, QFileDialog, QFormLayout,
    QGroupBox, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget, QHeaderView, QAbstractItemView)

from .actions import Actions
from .demo import site
from .library import Library
from .model import Stop
from .selection import draft
from .worker import Worker


STYLE = '''
QWidget { font-size: 15px; color: #18354b; background: #f4f7fa; }
QGroupBox { border: 1px solid #bccdd9; border-radius: 9px; margin-top: 14px; padding-top: 12px; font-weight: bold; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top right; padding: 0 6px; }
QLineEdit, QComboBox, QPushButton, QTableWidget { background: white; border: 2px solid #bdcdda; border-radius: 6px; padding: 5px; }
QPushButton:hover { background: #d7f3ef; }
QPushButton[primary="true"]:enabled { background: #006b64; color: white; }
QPushButton:disabled, QComboBox:disabled { color: #667787; background: #e9eef3; }
QPushButton:focus, QComboBox:focus, QLineEdit:focus, QTableWidget:focus { border: 2px solid #cb5600; }
QLabel#status { background: #d8efee; padding: 9px; border-radius: 6px; }
'''


def plain(text=''):
    label = QLabel(text)
    label.setTextFormat(Qt.PlainText)
    label.setWordWrap(True)
    return label


def field(layout, text, widget):
    label = QLabel(text)
    label.setBuddy(widget)
    widget.setAccessibleName(text)
    layout.addWidget(label)
    layout.addWidget(widget, 1)
    return widget


def button(layout, text, callback, primary=False):
    btn = QPushButton(text)
    btn.setProperty('primary', primary)
    btn.clicked.connect(callback)
    layout.addWidget(btn)
    return btn


def line(layout):
    row = QHBoxLayout()
    layout.addLayout(row)
    return row


class Window(Actions, QWidget):
    def __init__(self, library, demo_url):
        super().__init__()
        self.library, self.demo_url = library, demo_url
        self.worker = self.project = self.folder = self.key = None
        self.closing = False
        self.setLayoutDirection(Qt.RightToLeft)
        self.setWindowTitle('WebExtract Studio')
        self.setStyleSheet(STYLE)
        self.setup_queue()
        self.resize(1020, 745)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 14, 20, 14)
        title = plain(self.tr('استخراج داده از وب'))
        title.setStyleSheet('font-size:23px; font-weight:bold')
        top = line(layout)
        top.addWidget(title, 1)
        self.plans = button(top, self.tr('صف و زمان‌بندی'), self.schedules)
        self.backups = button(top, self.tr('پشتیبان و بازیابی'), self.archive)
        self.source = QGroupBox(self.tr('۱   پروژه و آدرس صفحه'))
        layout.addWidget(self.source)
        src = QVBoxLayout(self.source)
        row = line(src)
        self.new = button(row, self.tr('پروژهٔ جدید'), self.reset)
        self.demo = button(row, self.tr('آزمایش با دادهٔ محلی'), self.example, True)
        self.saved = field(row, self.tr('پروژه‌های ذخیره‌شده'), QComboBox())
        self.saved.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.saved.setMinimumContentsLength(12)
        self.saved.activated.connect(self.restore)
        row = line(src)
        self.url = field(row, self.tr('آدرس صفحه'), QLineEdit())
        self.url.setLayoutDirection(Qt.LeftToRight)
        self.url.setAlignment(Qt.AlignLeft | Qt.AlignAbsolute)
        self.url.setPlaceholderText('https://example.org/products')
        self.url.textChanged.connect(self.clear_preview)
        self.url.returnPressed.connect(self.choose)
        self.pick = button(row, self.tr('انتخاب داده در مرورگر'), self.choose, True)
        src.addWidget(plain(self.tr('در مرورگر روی یک ردیف بزنید. سپس متن و لینک دلخواه را انتخاب کنید و «نمایش نمونه» را بزنید.')))
        preview = QGroupBox(self.tr('۲   پیش‌نمایش صفحهٔ اول'))
        layout.addWidget(preview, 1)
        box = QVBoxLayout(preview)
        self.count = plain()
        box.addWidget(self.count)
        self.table = QTableWidget()
        self.table.setAccessibleName(self.tr('نمونهٔ ردیف‌های انتخابی'))
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        box.addWidget(self.table)
        row = line(box)
        self.transform = button(row, self.tr('تبدیل داده'), self.rules)
        self.advanced = button(row, self.tr('تنظیمات پیشرفته'), self.edit)
        row.addStretch()
        self.confirm = button(row, self.tr('تأیید و ذخیرهٔ پروژه'), self.save)
        self.start = button(row, self.tr('اجرای استخراج'), self.extract, True)
        self.cancel = button(row, self.tr('لغو'), self.stop)
        self.status = plain(self.tr('برای شروع، آدرس صفحه را وارد کنید یا آزمایش محلی را انتخاب کنید.'))
        self.status.setObjectName('status')
        layout.addWidget(self.status)
        history = QGroupBox(self.tr('۳   نتیجه و ذخیرهٔ خروجی'))
        layout.addWidget(history)
        bottom = QVBoxLayout(history)
        row = line(bottom)
        self.history = field(row, self.tr('تاریخچه؛ تازه‌ترین اجرا در ابتدا'), QComboBox())
        self.history.currentIndexChanged.connect(self.show_run)
        self.open_dir = button(row, self.tr('پوشهٔ خروجی'), self.open_folder)
        self.csv = button(row, self.tr('ذخیرهٔ ⁦CSV⁩'), self.copy_csv, True)
        self.excel = button(row, self.tr('Excel'), lambda: self.copy_file('xlsx'))
        self.jsonl = button(row, self.tr('JSONL'), lambda: self.copy_file('jsonl'))
        row = line(bottom)
        self.summary = plain()
        row.addWidget(self.summary, 1)
        self.resume = button(row, self.tr('ادامهٔ اجرا'), self.resume_run)
        self.recheck = button(row, self.tr('بازگشت به پیش‌نمایش'), self.review)
        self.resumable = False
        self.clear_preview()
        self.refresh_projects()
        self.refresh_history()
        self.new.setFocus()

    def controls(self):
        idle = self.worker is None
        self.backups.setEnabled(idle)
        self.transform.setEnabled(idle and self.project is not None)
        self.resume.setEnabled(idle and self.resumable)
        self.recheck.setEnabled(idle and self.folder is not None)
        self.source.setEnabled(idle)
        self.advanced.setEnabled(idle and self.project is not None)
        self.confirm.setEnabled(idle and self.project is not None and self.key is None)
        self.start.setEnabled(idle and self.key is not None)
        self.cancel.setEnabled(not idle)

    def clear_preview(self):
        self.project = self.key = None
        self.table.setRowCount(0)
        self.table.setColumnCount(0)
        self.count.setText(self.tr('پس از انتخاب، حداکثر پنج ردیف اینجا نمایش داده می‌شود.'))
        self.saved.setCurrentIndex(0)
        self.status.setText(self.tr('برای انتخاب ردیف و ستون‌ها، صفحه را در مرورگر باز کنید.'))
        self.controls()

    def reset(self):
        self.url.clear()
        self.clear_preview()
        self.status.setText(self.tr('آدرس یک صفحهٔ مجاز با ردیف‌های تکرارشونده را وارد کنید.'))
        self.url.setFocus()

    def example(self):
        self.url.setText(self.demo_url)
        self.choose()

    def labels(self):
        return dict(row=self.tr('روی یک ردیف نمونه کلیک کنید؛ در آزمایش محلی روی خانهٔ اول بزنید.'),
            text=self.tr('روی متن دلخواه بزنید؛ در آزمایش محلی «سیب» را انتخاب کنید.'),
            link=self.tr('روی لینک بزنید؛ برای گرفتن آدرس «سیب» دوباره روی آن بزنید.'),
            rows=self.tr('ردیف‌ها:'), cols=self.tr('ستون‌ها:'), textButton=self.tr('متن'),
            linkButton=self.tr('لینک'), resetButton=self.tr('انتخاب دوباره'), doneButton=self.tr('نمایش نمونه'),
            ambiguous=self.tr('انتخاب مبهم یا تکراری است. یک مورد مشخص در ردیف‌های مشابه را انتخاب کنید.'),
            inside=self.tr('داخل ردیف مشخص‌شده کلیک کنید. برای لینک باید روی خود پیوند بزنید.'))

    def choose(self):
        if self.worker:
            return
        try:
            project = draft(self.url.text().strip())
        except (Stop, ValueError):
            self.status.setText(self.tr('آدرس کامل و معتبر با پیشوند ⁦https://⁩ یا ⁦http://⁩ وارد کنید.'))
            return
        if project.start_url == self.demo_url:
            project = replace(project, pagination='next', next_css='#next', max_pages=4)
        self.begin(Worker(project, labels=self.labels()))

    def begin(self, worker):
        self.worker = worker
        if not worker.folder:
            self.clear_preview()
        self.controls()
        self.status.setText(self.tr('در حال آماده‌سازی صفحه… برای انتخاب به پنجرهٔ مرورگر بروید.')
                            if worker.labels else self.tr('در حال پردازش…'))
        self.cancel.setFocus()
        worker.progress.connect(self.progress)
        worker.finished.connect(self.finish)
        worker.start()

    def stop(self):
        if self.worker and self.cancel.isEnabled():
            self.worker.cancel()
            self.cancel.setEnabled(False)
            self.status.setText(self.tr('در حال لغو و بستن مرورگر…'))

    def closeEvent(self, event):
        if self.worker:
            self.closing = True
            self.stop()
            event.ignore()
        else:
            self.timer.stop()
            event.accept()

    def message(self, reason):
        if reason.startswith(('robots', 'access_denied', 'domain_denied', 'captcha')):
            return self.tr('دسترسی مجاز نیست یا سایت تأیید انسانی می‌خواهد. عملیات متوقف شد.')
        return {
            'user_cancelled': self.tr('انتخاب لغو شد. می‌توانید دوباره شروع کنید.'),
            'no_rows': self.tr('نتیجه خالی است. ردیف یا ستون دیگری را انتخاب کنید.'),
            'ambiguous': self.tr('انتخاب مبهم است؛ در هر ردیف فقط یک مقدار برای هر ستون انتخاب کنید.'),
            'bad_selector': self.tr('نشانگر معتبر نیست. انتخاب را در مرورگر تکرار کنید.'),
            'browser_error': self.tr('مرورگر آماده نیست. نصب کامل کرومیوم و دسترسی به نمایشگر را بررسی کنید.'),
            'storage': self.tr('خواندن یا ذخیره ممکن نشد. دسترسی و فضای دیسک را بررسی کنید.'),
            'network_error': self.tr('صفحه دریافت نشد. اتصال و آدرس را بررسی کنید.'),
            'unexpected': self.tr('پردازش انجام نشد. صفحه و نصب برنامه را بررسی کنید.')
        }.get(reason, self.tr('صفحه در دسترس یا پشتیبانی‌شده نیست؛ صفحه‌ای با جدول یا فهرست ثابت انتخاب کنید.'))

    def describe(self, event):
        state = {'running': self.tr('در حال استخراج'), 'page': self.tr('صفحه ذخیره شد'),
                 'retry': self.tr('تلاش دوباره'), 'completed': self.tr('تکمیل شد'),
                 'cancelled': self.tr('لغو شد؛ داده‌های ذخیره‌شده باقی ماندند.')}.get(event.state)
        if event.state == 'completed' and not event.new and not event.mismatches:
            state = self.message('no_rows')
        return self.tr('{state}  |  صفحه: {pages}   جدید: {new}   تکراری: {dup}   نامعتبر: {bad}   ناسازگاری تعداد یا نوع: {errors}').format(errors=event.mismatches,
            state=state or self.message(event.reason), pages=event.pages, new=event.new,
            dup=event.duplicate, bad=event.invalid)

    @Slot(object)
    def progress(self, event):
        self.status.setText(self.describe(event))

    @Slot()
    def finish(self):
        job, self.worker = self.worker, None
        job.deleteLater()
        if self.plan:
            try:
                self.queue.finish(self.plan, job.result.state if job.result else 'failed')
            except sqlite3.Error:
                job.error = 'storage'
            self.plan = None
        if job.error:
            if not job.folder and not job.labels:
                self.project = job.project
            self.status.setText(self.message(job.error))
        if job.folder:
            if not job.error:
                self.progress(job.result)
            try:
                self.refresh_history()
                self.history.setCurrentIndex(self.history.findData(job.folder.name))
            except sqlite3.Error:
                self.status.setText(self.message('storage'))
        elif not job.error:
            self.project, count, rows = job.result
            self.count.setText(self.tr('تطابق: {n} ردیف   •   نمونه: {k} ردیف   •   ستون اول معیار حذف تکرار است.').format(n=count, k=len(rows)))
            self.table.setColumnCount(len(self.project.columns))
            self.table.setHorizontalHeaderLabels([self.tr('لینک {}').format(i) if c.kind == 'link'
                else self.tr('متن {}').format(i) for i, c in enumerate(self.project.columns, 1)])
            self.table.setRowCount(len(rows))
            for i, values in enumerate(rows):
                for j, value in enumerate(values):
                    item = QTableWidgetItem(value)
                    if self.project.columns[j].kind == 'link':
                        item.setTextAlignment(Qt.AlignLeft | Qt.AlignAbsolute | Qt.AlignVCenter)
                    self.table.setItem(i, j, item)
        if not job.folder and not job.error:
            self.status.setText(self.tr('نمونه را بررسی کنید. اگر درست است، پروژه را تأیید و ذخیره کنید.'))
        self.controls()
        self.confirm.setEnabled(self.confirm.isEnabled() and self.table.rowCount() > 0)
        if self.closing:
            self.close()
        elif self.confirm.isEnabled():
            self.confirm.setFocus()
        elif job.folder and self.csv.isEnabled():
            self.csv.setFocus()
        else:
            self.pick.setFocus()

    def edit(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr('تنظیمات پیشرفته — نشانگرهای CSS'))
        form = QFormLayout(dialog)
        fields = []
        for title, css in [(self.tr('ردیف'), self.project.row)] + [(c.name, c.css) for c in self.project.columns]:
            control = QLineEdit(css)
            control.setLayoutDirection(Qt.LeftToRight)
            control.setMinimumWidth(320)
            form.addRow(title, control)
            fields.append(control)
        ok = QPushButton(self.tr('پیش‌نمایش دوباره'))
        ok.clicked.connect(dialog.accept)
        form.addRow(ok)
        if dialog.exec():
            try:
                columns = tuple(replace(c, css=f.text()) for c, f in zip(self.project.columns, fields[1:]))
                project = replace(self.project, row=fields[0].text(), columns=columns)
            except ValueError:
                self.status.setText(self.message('bad_selector'))
                return
            self.begin(Worker(project))

    def save(self):
        try:
            self.key = self.library.save(self.project, self.project.start_url == self.demo_url)
            self.refresh_projects()
        except sqlite3.Error:
            self.status.setText(self.message('storage'))
            return
        self.controls()
        self.status.setText(self.tr('پروژه ذخیره شد. برای دریافت داده‌ها «اجرای استخراج» را بزنید.'))
        self.start.setFocus()

    def refresh_projects(self):
        self.saved.clear()
        self.saved.addItem(self.tr('باز کردن پروژه…'))
        for key, spec, demo in self.library.projects():
            url = self.tr('آزمایش محلی') if demo else '\u2066' + json.loads(spec)['start_url'] + '\u2069'
            self.saved.addItem(f'{key}  ·  {url}', key)
        self.saved.setCurrentIndex(max(0, self.saved.findData(self.key)))

    def restore(self, index):
        if not index:
            return
        try:
            project = self.library.load(self.saved.itemData(index), self.demo_url)
        except (ValueError, KeyError, TypeError, Stop, sqlite3.Error):
            self.status.setText(self.message('storage'))
            return
        self.url.setText(project.start_url)
        self.begin(Worker(project))

    def extract(self):
        self.launch(self.key)

    def refresh_history(self):
        self.history.clear()
        self.hist_keys = {}
        for date, key, name in self.library.history():
            self.hist_keys[name] = key
            self.history.addItem(self.tr('پروژهٔ {}  ·  ⁦{}⁩').format(key, date), name)
        self.show_run()

    def show_run(self):
        self.folder = None
        self.resumable = False
        self.csv.setEnabled(False)
        self.excel.setEnabled(False)
        self.jsonl.setEnabled(False)
        self.open_dir.setEnabled(False)
        self.summary.setText(self.tr('هنوز اجرایی ثبت نشده است.'))
        if self.history.currentData():
            try:
                self.folder, event = self.library.last_event(self.history.currentData())
                self.history_key = self.hist_keys[self.folder.name]
                self.resumable = event.state != 'completed' and (self.folder/'lease.sqlite3').exists()
                self.summary.setText(self.describe(event))
                if event.state in ('page', 'running', 'retry') and not self.worker:
                    self.summary.setText(self.tr('اجرای ناتمام؛ برای بازیابی «ادامهٔ اجرا» را بزنید.'))
                self.excel.setEnabled(bool(event.new) and (self.folder/'records.xlsx').is_file())
                self.jsonl.setEnabled(bool(event.new) and (self.folder/'records.jsonl').is_file())
                self.csv.setEnabled(bool(event.new) and (self.folder / 'records.csv').is_file())
                self.open_dir.setEnabled(True)
            except (ValueError, TypeError, OSError, sqlite3.Error):
                self.summary.setText(self.tr('نتیجهٔ این اجرا پیدا نشد یا قابل خواندن نیست.'))

        self.resume.setEnabled(not self.worker and self.resumable)
        self.recheck.setEnabled(not self.worker and self.folder is not None)

    def open_folder(self):
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.folder))):
            self.status.setText(self.message('storage'))

    def copy_csv(self):
        self.copy_file('csv')

    def copy_file(self, ext):
        source = self.folder / ('records.'+ext)
        name, _ = QFileDialog.getSaveFileName(self, self.tr('ذخیرهٔ خروجی'), source.name, f'{ext.upper()} (*.{ext})')
        if name:
            try:
                shutil.copyfile(source, name)
                self.status.setText(self.tr('فایل ذخیره شد.'))
            except OSError:
                self.status.setText(self.message('storage'))


def main():
    app = QApplication(sys.argv)
    app.setApplicationName('WebExtractStudio')
    app.setApplicationVersion('1.0.0')
    translator = QTranslator(app)
    if translator.load('qtbase_fa', QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
        app.installTranslator(translator)
    app.setLayoutDirection(Qt.RightToLeft)
    try:
        library = Library(Path(QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation)))
        try:
            lock = QLockFile(str(library.root / 'desktop.lock'))
            lock.setStaleLockTime(0)
            if not lock.tryLock(0):
                QMessageBox.warning(None, 'WebExtract Studio', 'برنامه باز است یا قفل پوشه در دسترس نیست.')
                return 1
            with site() as server:
                window = Window(library, server.url + '/one')
                window.show()
                return app.exec()
        finally:
            library.db.close()
    except (OSError, sqlite3.Error):
        QMessageBox.critical(None, 'WebExtract Studio', app.translate('Window', 'پوشهٔ محلی یا سرور نمونه در دسترس نیست.'))
        return 1


if __name__ == '__main__':
    sys.exit(main())
