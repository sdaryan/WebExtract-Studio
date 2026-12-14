"""Select on an isolated snapshot; verify on a fresh, script-disabled DOM."""
import asyncio
from dataclasses import asdict, replace
from pathlib import Path
from urllib.parse import urlsplit

from playwright.async_api import Error
from .browser import READ_ROWS, browser_options, driver
from .model import Limits, Project, Column, Stop
from .network import Network, AGENT


def draft(url):
    return Project(1, url, (urlsplit(url).hostname or '',), 'body',
                   (Column('sample', 'a'),), ('sample',), 1)


async def snapshot(browser, document, interactive):
    url, mime, body = document
    context = await browser.new_context(offline=True, service_workers='block',
                                        accept_downloads=False, java_script_enabled=interactive)
    page = await context.new_page()
    page.set_default_timeout(15000)
    # Only the Playwright evaluator may run code. Never serve another navigation.
    served = False

    async def intercept(route):
        nonlocal served
        req = route.request
        if not served and req.is_navigation_request() and req.frame == page.main_frame:
            served = True
            await route.fulfill(content_type=mime, body=body, headers={
                'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; "
                                           "form-action 'none'; sandbox allow-scripts allow-same-origin"})
        else:
            await route.abort()

    await context.route('**/*', intercept)
    await page.goto(url)
    if await page.locator('meta[http-equiv="refresh" i]').count():
        raise Stop('unsupported')
    return page


async def pick(page, project, labels):
    await page.evaluate(Path(__file__).with_name('picker.js').read_text('utf-8'), labels)
    while not page.is_closed():
        await asyncio.sleep(.12)
        result = await page.evaluate('window.__wesResult')
        if result:
            if not isinstance(result, dict) or result.get('unsupported'):
                raise Stop('unsupported')
            if result.get('cancel'):
                break
            columns = tuple(Column(**c) for c in result['columns'])
            return replace(project, row=result['row'], columns=columns, key=(columns[0].name,))
    raise Stop('user_cancelled')


async def samples(page, project):
    cols = [asdict(c) for c in project.columns]
    try:
        check = await page.evaluate('''([selector, cols]) => {
            const rows=Array.from(document.querySelectorAll(selector));
            return [rows.length, cols.map(c=>rows.map(r=>r.querySelectorAll(c.css).length)
                .reduce((a,b)=>Math.max(a,b),0))];
        }''', [project.row, cols])
        count, maxima = check
        if not count or 0 in maxima:
            raise Stop('no_rows')
        if max(maxima) > 1:
            raise Stop('ambiguous')
        values = await page.locator('css=' + project.row).evaluate_all(
            '(rows,cols)=>(' + READ_ROWS + ')(rows.slice(0,5),cols)', cols)
    except Error as exc:
        raise Stop('bad_selector') from exc
    if not any(any(row) for row in values):
        raise Stop('no_rows')
    from .rules import convert
    for row in values:
        for i, col in enumerate(project.columns):
            try:
                row[i] = str(convert(col, row[i]))
            except ValueError:
                row[i] = '⚠ ناسازگار'
    return project, count, values


async def preview(project, labels=None, *, headless=False):
    async with driver() as pw:
        client = await pw.request.new_context(user_agent=AGENT + '/0.1')
        try:
            doc = await Network(client, project, Limits(), lambda _: None).document(project.start_url)
        finally:
            await client.dispose()
        browser = await pw.chromium.launch(headless=headless or labels is None, **browser_options())
        try:
            if labels is not None:
                page = await snapshot(browser, doc, True)
                try:
                    project = await pick(page, project, labels)
                except Error:
                    if page.is_closed() or not browser.is_connected():
                        raise Stop('user_cancelled') from None
                    raise
                await page.context.close()
            page = await snapshot(browser, doc, False)
            return await samples(page, project)
        finally:
            await browser.close()
