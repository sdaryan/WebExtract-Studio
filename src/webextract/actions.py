"""Secondary desktop actions. The main window remains the only worker owner."""
import sqlite3
from time import time
from PySide6.QtCore import QDateTime, Qt, QUrl, QTimer
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDateTimeEdit, QDialog,
    QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSpinBox, QVBoxLayout)
from .backup import backup, restore
from .model import Stop
from .schedule import Queue
from .worker import Worker
from dataclasses import replace


class Actions:
    def setup_queue(self):
        self.plan = None
        self.queue = Queue(self.library.db)
        self.queue.recover()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(1000)

    def launch(self, key, folder=None):
        project = self.library.load(key, self.demo_url)
        dest = folder or self.library.destination()
        self.library.remember(key, dest)
        self.begin(Worker(project, folder=dest, key=key, demo=project.start_url == self.demo_url,
                          resume=folder is not None))

    def tick(self):
        if self.closing or not self.isVisible():
            return
        try:
            job = self.queue.poll(time(), not self.worker and not QApplication.activeModalWidget())
            if job:
                self.plan, key = job
                self.launch(key)
        except (OSError, ValueError, KeyError, TypeError, Stop, sqlite3.Error):
            if self.plan and not self.worker:
                self.queue.finish(self.plan, 'failed')
                self.plan = None
            self.status.setText(self.message('storage'))

    def schedules(self):
        from .gui import button, line, plain
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr('صف و زمان‌بندی'))
        layout = QVBoxLayout(dialog)
        layout.addWidget(plain(self.tr('فقط هنگام باز بودن برنامه فعال است. در زمان اجرای کار دیگر یا باز بودن پنجرهٔ تنظیمات، کار در صف می‌ماند. نوبت‌های گذشته با تأخیر بیش از ۵ ثانیه ثبت می‌شوند و دوباره اجرا نمی‌شوند.')))
        form = QFormLayout()
        layout.addLayout(form)
        projects = QComboBox()
        for i in range(1, self.saved.count()):
            projects.addItem(self.saved.itemText(i), self.saved.itemData(i))
        projects.setCurrentIndex(max(0, projects.findData(self.key)))
        form.addRow(self.tr('پروژهٔ ذخیره‌شده'), projects)
        due = QDateTimeEdit(QDateTime.currentDateTime().addSecs(60))
        due.setDisplayFormat('yyyy-MM-dd HH:mm:ss')
        due.setLayoutDirection(Qt.LeftToRight)
        due.setCalendarPopup(True)
        form.addRow(self.tr('شروع به وقت محلی'), due)
        minutes = QSpinBox()
        minutes.setRange(0, 525600)
        minutes.setSpecialValueText(self.tr('فقط یک بار'))
        form.addRow(self.tr('تکرار هر چند دقیقه؟'), minutes)
        plans = QComboBox()
        plans.setMinimumWidth(580)
        states = {'scheduled':'زمان‌بندی‌شده', 'queued':'در صف', 'running':'در حال اجرا',
                  'finished':'پایان', 'disabled':'غیرفعال', 'missed':'جاافتاده', 'cancelled':'لغوشده',
                  'completed':'موفق', 'failed':'خطا', 'stopped':'توقف', 'interrupted':'قطع برنامه'}
        note = plain()

        def refresh():
            selected = plans.currentData()
            plans.clear()
            for pid, key, stamp, period, state, missed, result in self.queue.rows():
                at = QDateTime.fromSecsSinceEpoch(stamp).toString('yyyy-MM-dd HH:mm:ss')
                freq = f'هر {period//60} دقیقه' if period else 'یک‌باره'
                plans.addItem(f'{pid} · پروژه {key} | {at} | {freq} | {states[state]} | جاافتاده {missed} | {states.get(result, "")}', pid)
            plans.setCurrentIndex(max(0, plans.findData(selected)))

        def add():
            stamp = due.dateTime().toSecsSinceEpoch()
            if stamp <= time() or not projects.currentData():
                note.setText(self.tr('پروژه و زمانی در آینده انتخاب کنید.'))
                return
            pid = self.queue.add(projects.currentData(), stamp, minutes.value()*60)
            refresh()
            plans.setCurrentIndex(plans.findData(pid))
            note.setText(self.tr('ثبت شد. برای شروع اجرای صف، این پنجره را ببندید.'))

        def change(state):
            pid = plans.currentData()
            if not pid or not self.queue.change(pid, state):
                note.setText(self.tr('این تغییر در وضعیت فعلی ممکن نیست.'))
            else:
                if pid == self.plan and state == 'cancelled':
                    self.stop()
                note.setText(self.tr('تغییر ثبت شد.'))
            refresh()

        button(layout, self.tr('ثبت زمان‌بندی'), add, True)
        layout.addWidget(plans)
        row = line(layout)
        for title, state in [('غیرفعال','disabled'), ('فعال','scheduled'), ('لغو برنامه','cancelled')]:
            button(row, self.tr(title), lambda _, s=state: change(s))
        button(row, self.tr('بستن'), dialog.accept)
        layout.addWidget(note)
        refresh()
        self.timer.timeout.connect(refresh)
        try:
            dialog.exec()
        finally:
            self.timer.timeout.disconnect(refresh)

    def resume_run(self):
        if self.folder and not self.worker:
            self.launch(self.history_key, self.folder)

    def review(self):
        self.restore(self.saved.findData(self.history_key))

    def rules(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr('تبدیل داده'))
        form = QFormLayout(dialog)
        form.addRow(QLabel(self.tr('عدد: ۱٬۲۳۴٫۵   •   تاریخ میلادی: 2026/01/31   •   مقدار جایگزین خالی، متن است.')))
        controls = []
        for col in self.project.columns:
            layout = QHBoxLayout()
            rule = QComboBox()
            for key, title in [('raw','بدون تبدیل'), ('space','حذف فاصلهٔ اضافی'), ('number','عدد'), ('date','تاریخ میلادی')]:
                if col.kind == 'text' or key == 'raw':
                    rule.addItem(self.tr(title), key)
            rule.setCurrentIndex(rule.findData(col.rule))
            empty = QLineEdit(col.empty)
            empty.setPlaceholderText(self.tr('جایگزین مقدار خالی'))
            layout.addWidget(rule)
            layout.addWidget(empty)
            form.addRow(col.name, layout)
            controls.append((col, rule, empty))
        apply = QPushButton(self.tr('نمایش نمونهٔ تبدیل‌شده'))
        apply.clicked.connect(dialog.accept)
        form.addRow(apply)
        if dialog.exec():
            cols = tuple(replace(c, rule=r.currentData(), empty=e.text()) for c,r,e in controls)
            self.begin(Worker(replace(self.project, columns=cols)))

    def archive(self):
        from .gui import button, plain
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr('پشتیبان پروژه‌ها'))
        layout = QVBoxLayout(dialog)
        layout.addWidget(plain(self.tr('فقط تعریف پروژه‌ها، بدون زمان‌بندی و نشست. فایل رمزگذاری نمی‌شود. فقط دادهٔ غیرحساس و پشتیبان مطمئن انتخاب کنید. آدرس دارای پارامتر یا فیلد حساس پذیرفته نمی‌شود. حداکثر ۱۶ مگابایت.')))
        data = QCheckBox(self.tr('خروجی‌های JSONL همهٔ اجراها را هم اضافه کن'))
        layout.addWidget(data)
        def action(load):
            chooser = QFileDialog.getOpenFileName if load else QFileDialog.getSaveFileName
            name, _ = chooser(dialog, self.tr('انتخاب فایل'), '', 'JSON (*.json)')
            if not name:
                return
            dialog.accept()
            try:
                if load:
                    target = restore(self.library, name)
                    self.refresh_projects()
                    if target:
                        QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))
                else:
                    backup(self.library, name, data.isChecked())
                self.status.setText(self.tr('بازیابی انجام شد.') if load else self.tr('پشتیبان ذخیره شد.'))
            except (ValueError, TypeError, Stop, KeyError, OSError, sqlite3.Error, RecursionError):
                self.status.setText(self.tr('نام فایل جدید، نسخهٔ پشتیبان، اندازه و نبود اطلاعات حساس را بررسی کنید.'))
        button(layout, self.tr('ساخت فایل جدید'), lambda: action(False))
        button(layout, self.tr('بازیابی از فایل'), lambda: action(True))
        dialog.exec()
