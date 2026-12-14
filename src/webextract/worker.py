"""One job owns one asyncio loop; only Qt signals cross into the window."""
import asyncio
import sqlite3
from threading import Event

from PySide6.QtCore import QThread, Signal
from playwright.async_api import Error

from . import engine, selection
from .model import Stop


class Worker(QThread):
    progress = Signal(object)

    def __init__(self, project, *, folder=None, labels=None, resume=False, demo=False, key=None):
        self.resume, self.demo, self.key = resume, demo, key
        super().__init__()
        self.project, self.folder, self.labels = project, folder, labels
        self.requested = Event()
        self.loop = self.interrupt = self.result = self.error = None

    def cancel(self):
        self.requested.set()
        if self.interrupt:
            try:
                self.loop.call_soon_threadsafe(self.interrupt)
            except RuntimeError:  # job finished before the click arrived
                pass

    async def execute(self):
        self.loop = asyncio.get_running_loop()
        stop = asyncio.Event()
        self.interrupt = stop.set if self.folder else asyncio.current_task().cancel
        if self.requested.is_set():
            if not self.folder:
                raise Stop('user_cancelled')
            stop.set()
        if self.folder:
            return await engine.run(self.project, self.folder, cancel=stop, resume=self.resume, demo=self.demo,
                                    on_event=self.progress.emit)
        return await selection.preview(self.project, self.labels)

    def run(self):
        try:
            self.result = asyncio.run(self.execute())
        except asyncio.CancelledError:
            self.error = 'user_cancelled'
        except Stop as exc:
            self.error = str(exc)
        except Error:
            self.error = 'browser_error'
        except (OSError, sqlite3.Error):
            self.error = 'storage'
        except (ValueError, TypeError, KeyError):
            self.error = 'unsupported'
        except Exception:
            self.error = 'unexpected'
