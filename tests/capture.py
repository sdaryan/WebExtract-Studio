"""Optional development capture: Qt offscreen + real Playwright snapshots."""
import asyncio
import io
from pathlib import Path
from unittest.mock import patch
from PIL import Image, ImageOps
from PySide6.QtWidgets import QFileDialog
from webextract import selection
from test_desktop import Desktop

out = Path(__file__).resolve().parents[1] / 'docs'
frames = []
Desktop.setUpClass()
test = Desktop('test_local_clicks_to_csv_and_restore')
test.setUp()
w = test.w


def frame(image):
    frames.append(ImageOps.pad(image.convert('RGB'), (1000, 700), color='#eeeeee'))


def grab():
    test.app.processEvents()
    path = test.root / 'qt.png'
    assert w.grab().save(str(path))
    frame(Image.open(path))


from time import monotonic, sleep


def wait_for_worker():
    end = monotonic() + 120
    while w.worker and monotonic() < end:
        test.app.processEvents()
        sleep(.02)
    assert w.worker is None, w.status.text()


original, picker = selection.preview, selection.pick


async def headless(project, labels):
    return await original(project, labels, headless=True)


async def interact(page, project, labels):
    task = asyncio.create_task(picker(page, project, labels))
    await page.locator('wes-picker').wait_for(state='attached')
    for selector in ['td', 'a', 'a', 'wes-picker #done']:
        target = page.locator(selector).first
        await target.hover()
        frame(Image.open(io.BytesIO(await page.screenshot())))
        await target.click()
    return await asyncio.wait_for(task, 5)


try:
    grab()
    with patch.object(selection, 'preview', headless), patch.object(selection, 'pick', interact):
        w.demo.click()
        wait_for_worker()
    assert w.table.rowCount() == 2, w.status.text()
    grab()
    assert w.grab().save(str(out/'UI.png'))
    w.confirm.click()
    grab()
    w.start.click()
    grab()
    wait_for_worker()
    assert w.excel.isEnabled(), w.status.text()
    grab()
    dest = test.root/'sample.xlsx'
    with patch.object(QFileDialog, 'getSaveFileName', return_value=(str(dest), 'Excel')):
        w.excel.click()
    assert dest.read_bytes() == (w.folder/'records.xlsx').read_bytes()
    grab()
    frames[0].save(out/'Demo.gif', save_all=True, append_images=frames[1:], duration=1400, loop=0)
finally:
    test.tearDown()
    test.doCleanups()
