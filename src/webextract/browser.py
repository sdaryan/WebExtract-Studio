"""Render approved HTML offline. A Next click proposes a URL, never fetches it."""
import asyncio
import os
from contextlib import asynccontextmanager
from dataclasses import asdict
from playwright.async_api import async_playwright
from .network import AGENT, Network
from .model import Stop

READ_ROWS = '''(rows, columns) => rows.map(row => columns.map(col => {
    const matches = row.querySelectorAll(col.css);
    if (matches.length !== 1) return null;
    const node = matches[0];
    if (col.kind === 'text') return node.innerText.trim();
    const raw = node.getAttribute('href');
    if (!raw || !raw.trim()) return '';
    try { return new URL(raw, document.baseURI).href; } catch { return 'invalid:'; }
}))'''


def browser_options():
    channel = os.environ.get('WEBEXTRACT_BROWSER_CHANNEL')
    return {'channel': channel} if channel in ('msedge', 'chrome') else {}


async def render(context, document, project, timeout, commit, last):
    url, mime, body = document
    page = await context.new_page()
    page.set_default_timeout(timeout * 1000)
    loaded = False
    proposals = []

    async def route(request_route):
        nonlocal loaded
        req = request_route.request
        if req.is_navigation_request() and req.frame == page.main_frame:
            if not loaded:
                loaded = True
                await request_route.fulfill(status=200, content_type=mime, body=body)
            else:
                proposals.append((req.method, req.url))
                await request_route.fulfill(status=200, content_type='text/html', body='<html></html>')
        else:
            await request_route.abort()

    try:
        await page.route('**/*', route)
        await page.goto(url, wait_until='load')
        rows = await page.locator('css=' + project.row).evaluate_all(
            READ_ROWS, [asdict(c) for c in project.columns])
        if proposals:
            raise Stop('unexpected_navigation')
        if not rows:
            raise Stop('no_rows')
        if last or project.pagination == 'single':
            commit(rows, None)
            return None
        button = page.locator('css=' + project.next_css).first
        if not await button.count() or not await button.is_enabled():
            commit(rows, None)
            return None
        await button.click()
        if len(proposals) != 1 or proposals[0][0] != 'GET':
            raise Stop('unsupported_next')
        commit(rows, proposals[0][1])
        return proposals[0][1]
    finally:
        await page.close()


@asynccontextmanager
async def driver():
    # Cancelling Playwright.__aenter__ leaves the pipe task waiting for a driver
    # with no owner. Finish the handshake before honouring an early cancel.
    startup = asyncio.create_task(async_playwright().start())
    try:
        pw = await asyncio.shield(startup)
    except asyncio.CancelledError:
        pw = await startup
        await pw.stop()
        raise
    try:
        yield pw
    finally:
        await pw.stop()


async def extract(project, limits, commit, retry, target, previous, pages):
    if not target:
        return
    async with driver() as pw:
        browser = await pw.chromium.launch(timeout=limits.timeout * 1000, **browser_options())
        try:
            context = await browser.new_context(offline=True, java_script_enabled=False,
                                                service_workers='block', accept_downloads=False)
            client = await pw.request.new_context(user_agent=AGENT + '/0.1')
            try:
                net = Network(client, project, limits, retry)
                seen = set(previous)
                for i in range(pages, project.max_pages):
                    document = await net.document(target)
                    if document[0] in seen:
                        raise Stop('pagination_loop')
                    seen.add(document[0])
                    target = await render(context, document, project, limits.timeout,
                                          lambda rows, url: commit(rows, url, seen),
                                          i + 1 == project.max_pages)
                    if not target:
                        break
            finally:
                await client.dispose()
        finally:
            await browser.close()
