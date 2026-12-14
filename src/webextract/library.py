"""Local desktop index. Records and progress stay in the engine's per-run Store."""
from contextlib import closing
from dataclasses import asdict, replace
import json
from pathlib import Path
import sqlite3
from uuid import uuid4

from .model import Event, Project


class Library:
    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db = sqlite3.connect(root / 'library.sqlite3')
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY, spec TEXT NOT NULL, demo INTEGER NOT NULL, UNIQUE(spec,demo));
            CREATE TABLE IF NOT EXISTS history (
                seq INTEGER PRIMARY KEY, project INTEGER NOT NULL REFERENCES projects(id),
                folder TEXT UNIQUE NOT NULL, created TEXT DEFAULT (datetime('now','localtime')));
        ''')

    def save(self, project, demo):
        with self.db:
            return self.insert(project, demo)

    def insert(self, project, demo):
        if demo:
            project = replace(project, start_url='http://127.0.0.1/one')
        data = json.dumps(asdict(project), sort_keys=True)
        self.db.execute('INSERT OR IGNORE INTO projects(spec,demo) VALUES (?,?)', (data, demo))
        return self.db.execute('SELECT id FROM projects WHERE spec=? AND demo=?', (data, demo)).fetchone()[0]

    def projects(self):
        return self.db.execute('SELECT id,spec,demo FROM projects ORDER BY id DESC').fetchall()

    def load(self, key, local_url):
        data, demo = self.db.execute('SELECT spec,demo FROM projects WHERE id=?', (key,)).fetchone()
        project = Project.parse(json.loads(data))
        return replace(project, start_url=local_url) if demo else project

    def destination(self):
        return self.root / 'runs' / uuid4().hex

    def remember(self, key, folder):
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO history(project,folder) VALUES (?,?)', (key, folder.name))

    def history(self):
        return self.db.execute('SELECT created,project,folder FROM history ORDER BY seq DESC').fetchall()

    def last_event(self, name):
        if len(name) != 32 or not all(c in '0123456789abcdef' for c in name):
            raise ValueError('folder')
        folder = self.root / 'runs' / name
        uri = (folder / 'run.sqlite3').resolve().as_uri() + '?mode=ro'
        with closing(sqlite3.connect(uri, uri=True)) as db:
            payload, = db.execute('SELECT payload FROM events ORDER BY seq DESC LIMIT 1').fetchone()
            return folder, Event(**json.loads(payload))
