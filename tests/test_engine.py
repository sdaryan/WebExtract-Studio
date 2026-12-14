import asyncio
import csv
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from webextract.demo import example, site
from webextract.engine import run
from webextract.model import Limits, Project, Stop
from webextract.network import retry_after


class LocalIntegration(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.server = self.enterContext(site())
        self.config = Project.parse(example(self.server.url))
        self.folder = Path(self.enterContext(TemporaryDirectory())) / 'result'
        # Exercise the normal engine startup timeout even on cold CI hosts.
        self.limits = Limits(interval=0.06, retries=1, backoff=0.01)
        self.events = []

    async def execute(self, path='/one', **changes):
        project = replace(self.config, start_url=self.server.url + path, **changes)
        result = await run(project, self.folder, limits=self.limits, on_event=self.events.append)
        self.assertEqual(result, self.events[-1])
        self.assertEqual(json.loads((self.folder / 'summary.json').read_text()), asdict(result))
        with sqlite3.connect(self.folder / 'run.sqlite3') as db:
            self.assertEqual(db.execute('SELECT count(*) FROM records').fetchone()[0], result.new)
            saved = [json.loads(s) for s, in db.execute('SELECT payload FROM events ORDER BY seq')]
            self.assertEqual(saved, list(map(asdict, self.events)))
        db.close()
        return result

    async def test_pagination_retry_dedup_export_and_rate(self):
        report = await self.execute()
        self.assertEqual((report.state, report.pages, report.new, report.duplicate, report.invalid,
                          report.retries), ('completed', 2, 3, 1, 1, 1))
        self.assertEqual([e.state for e in self.events], ['running', 'page', 'retry', 'page', 'completed'])
        self.assertEqual(self.server.hits, {'/robots.txt': 1, '/one': 1, '/two': 2})
        times = [t for _, t in self.server.times]
        self.assertGreaterEqual(times[1] - times[0], 0.04)
        self.assertGreaterEqual(times[-1] - times[-2], 0.98)
        records = [json.loads(x) for x in (self.folder / 'records.jsonl').read_text('utf-8').splitlines()]
        self.assertEqual([x['sku'] for x in records], ['A', 'B', 'C'])
        self.assertEqual(records[0]['url'], self.server.url + '/item/A')
        with (self.folder / 'records.csv').open(encoding='utf-8-sig', newline='') as f:
            self.assertEqual(list(csv.DictReader(f)), records)

    async def test_allowed_redirect_and_single(self):
        report = await self.execute('/inside', pagination='single', key=('title', 'url'))
        self.assertEqual((report.state, report.pages, report.new), ('completed', 1, 2))
        self.assertNotIn('/two', self.server.hits)

    async def test_page_ceiling(self):
        report = await self.execute(max_pages=1)
        self.assertEqual(report.pages, 1)
        self.assertNotIn('/two', self.server.hits)

    async def test_different_project_key(self):
        self.server.hits['/two'] = 1
        report = await self.execute(key=('title',))
        self.assertEqual((report.new, report.invalid, report.duplicate), (4, 0, 1))

    async def test_redirect_domain(self):
        self.assertEqual((await self.execute('/redirect')).reason, 'domain_denied')
        self.assertEqual(self.server.hits, {'/robots.txt': 1, '/redirect': 1})

    async def test_next_domain(self):
        report = await self.execute('/external-next')
        self.assertEqual((report.reason, report.new), ('domain_denied', 1))
        self.assertNotIn('/one', self.server.hits)

    async def test_robots_on_redirect(self):
        self.assertEqual((await self.execute('/forbidden-redirect')).reason, 'robots_denied')
        self.assertNotIn('/private', self.server.hits)

    async def test_robots_start(self):
        self.assertEqual((await self.execute('/private')).reason, 'robots_denied')
        self.assertEqual(self.server.hits, {'/robots.txt': 1})

    async def test_access(self):
        report = await self.execute('/blocked')
        self.assertEqual((report.reason, report.retries), ('access_denied_403', 0))

    async def test_html_denial(self):
        report = await self.execute('/denial')
        self.assertEqual((report.reason, report.retries), ('access_denied', 0))

    async def test_captcha(self):
        report = await self.execute('/captcha')
        self.assertEqual((report.reason, report.retries), ('captcha_or_challenge', 0))

    async def test_retry_ceiling(self):
        report = await self.execute('/busy')
        self.assertEqual((report.reason, report.retries, self.server.hits['/busy']), ('http_503', 1, 2))

    async def test_cancel_during_backoff_keeps_first_commit(self):
        stop = asyncio.Event()
        # Time cancellation from retry, not from cold browser startup.
        retry_seen = asyncio.Event()
        def watch(event):
            if event.state == 'retry':
                stop.set()
                retry_seen.set()
        task = asyncio.create_task(run(self.config, self.folder, cancel=stop, on_event=watch,
                                       limits=replace(self.limits, backoff=45)))
        try:
            await asyncio.wait_for(retry_seen.wait(), 60)
            result = await asyncio.wait_for(task, 15)
        finally:
            if not task.done():
                task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        self.assertEqual((result.state, result.new), ('cancelled', 2))
        self.assertEqual(self.server.hits['/two'], 1)
        self.assertEqual(len((self.folder / 'records.jsonl').read_text('utf-8').splitlines()), 2)

    async def test_pre_cancel(self):
        stop = asyncio.Event()
        stop.set()
        result = await run(self.config, self.folder, cancel=stop)
        self.assertEqual((result.state, result.new, self.server.hits), ('cancelled', 0, {}))
        with self.assertRaises(FileExistsError):
            await run(self.config, self.folder)


class Validation(unittest.TestCase):
    def test_date_retry_after(self):
        header = format_datetime(datetime.now(timezone.utc) + timedelta(seconds=60), usegmt=True)
        self.assertTrue(58 <= retry_after(header) <= 60)

    def test_invalid_projects(self):
        spec = example('http://127.0.0.1')
        for override in ({'version': 2}, {'key': ['other']}, {'max_pages': 0}, {'next_css': ''}):
            with self.assertRaises(ValueError):
                Project.parse({**spec, **override})
        for url in ('file:///one', 'http://localhost/one', 'http://127.0.0.1/a/%2e%2e/private'):
            with self.assertRaises(Stop):
                Project.parse({**spec, 'start_url': url})
