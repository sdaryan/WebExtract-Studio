import asyncio
from contextlib import closing
import sqlite3
from dataclasses import replace
from pathlib import Path
from typing import Callable
from playwright.async_api import Error, TimeoutError as BrowserTimeout

from .browser import extract
from .model import Project, Event, Limits, Stop
from .output import export
from .storage import Store


async def run(project: Project, folder: Path, *, limits: Limits = Limits(),
              cancel: asyncio.Event | None = None,
              resume=False, demo=False,
              on_event: Callable[[Event], None] = lambda event: None) -> Event:
    """Create a new run directory. GUI should set cancel on this event loop."""
    if not resume:
        folder.mkdir(parents=True, exist_ok=False)
    with closing(sqlite3.connect(folder / 'lease.sqlite3', timeout=0)) as lease:
        lease.execute('BEGIN EXCLUSIVE')
        store = Store(folder / 'run.sqlite3', resume)
        try:
            current, target, previous = store.start(project, resume, demo)
            return await _execute(project, folder, limits, cancel, on_event, store, current, target, previous)
        finally:
            store.db.close()


async def _execute(project, folder, limits, cancel, on_event, store, current, target, previous):

    def publish(event):
        nonlocal current
        if event.state != 'page':  # page snapshot is already committed with its records
            store.log(event)
        current = event
        on_event(event)

    def commit(rows, url, seen):
        publish(store.ingest(project, rows, current, url, seen))

    def retry(reason):
        publish(replace(current, state='retry', retries=current.retries + 1, reason=reason))

    async def work():
        if cancel and cancel.is_set():
            raise Stop('user_cancelled')
        job = asyncio.create_task(extract(project, limits, commit, retry, target, previous, current.pages))
        watcher = asyncio.create_task(cancel.wait()) if cancel else None
        try:
            if watcher:
                await asyncio.wait((job, watcher), return_when=asyncio.FIRST_COMPLETED)
                if watcher.done() and not job.done():
                    raise Stop('user_cancelled')
            await job
        finally:
            tasks = [job] + ([watcher] if watcher else [])
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)

    try:
        publish(current)
        interrupted = False
        try:
            await work()
            final = replace(current, state='completed', reason='')
        except Stop as exc:
            state = 'cancelled' if str(exc) == 'user_cancelled' else 'stopped'
            final = replace(current, state=state, reason=str(exc))
        except asyncio.CancelledError:
            interrupted = True
            final = replace(current, state='cancelled', reason='task_cancelled')
        except BrowserTimeout:
            final = replace(current, state='failed', reason='browser_timeout')
        except Error:
            final = replace(current, state='failed', reason='browser_error')
        export(folder, project, store, final)
        publish(final)
        if interrupted:
            raise asyncio.CancelledError
        return final
    except (OSError, ValueError, sqlite3.Error):
        store.log(replace(current, state='failed', reason='storage'))
        raise
