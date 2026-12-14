import json
import sqlite3
from dataclasses import asdict, replace
from hashlib import sha256
from urllib.parse import urlsplit
from .model import Event
from .rules import convert


class Store:
    def __init__(self, path, resume=False):
        if resume and not path.is_file():
            raise ValueError('missing run')
        self.db = sqlite3.connect(path)
        if not resume:
            self.db.executescript('''
                CREATE TABLE records (seq INTEGER PRIMARY KEY, identity TEXT UNIQUE, payload TEXT NOT NULL);
                CREATE TABLE events (seq INTEGER PRIMARY KEY, payload TEXT NOT NULL);
                CREATE TABLE checkpoint (id INTEGER PRIMARY KEY, spec TEXT, target TEXT, seen TEXT);
            ''')

    def start(self, project, resume, demo):
        spec = asdict(project)
        if demo:
            spec['start_url'] = 'local-demo'
        fingerprint = sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
        if not resume:
            with self.db:
                self.db.execute('INSERT INTO checkpoint VALUES (1,?,?,?)', (fingerprint, project.start_url, '[]'))
            return Event('running'), project.start_url, []
        saved, target, urls = self.db.execute('SELECT spec,target,seen FROM checkpoint').fetchone()
        if saved != fingerprint:
            raise ValueError('project changed')
        last = self.db.execute('SELECT payload FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        event = Event(**json.loads(last[0])) if last else Event('running')
        if event.state == 'completed':
            raise ValueError('already completed')
        def rebase(url):
            if not demo or not url:
                return url
            parsed = project.check(url)
            return parsed._replace(netloc=urlsplit(project.start_url).netloc).geturl()
        return replace(event, state='running', reason=''), rebase(target), list(map(rebase, json.loads(urls)))

    def log(self, event):
        with self.db:
            self._append(event)

    def _append(self, event):
        self.db.execute('INSERT INTO events(payload) VALUES (?)', (json.dumps(asdict(event)),))

    def ingest(self, project, rows, event, target, seen):
        fresh = dup = bad = mismatch = 0
        with self.db:
            for values in rows:
                try:
                    record = {c.name: convert(c, v) for c, v in zip(project.columns, values, strict=True)}
                except ValueError:
                    mismatch += 1
                    bad += 1
                    continue
                if any(record[k] == '' for k in project.key):
                    bad += 1
                    continue
                key = json.dumps([record[k] for k in project.key])
                cur = self.db.execute('INSERT INTO records(identity,payload) VALUES (?,?) '
                                      'ON CONFLICT(identity) DO NOTHING', (key, json.dumps(record)))
                fresh += cur.rowcount
                dup += 1 - cur.rowcount
            result = replace(event, state='page', reason='', pages=event.pages + 1,
                             new=event.new + fresh, duplicate=event.duplicate + dup,
                             invalid=event.invalid + bad, mismatches=event.mismatches + mismatch)
            self.db.execute('UPDATE checkpoint SET target=?,seen=? WHERE id=1', (target, json.dumps(sorted(seen))))
            self._append(result)
        return result

    def records(self):
        for (payload,) in self.db.execute('SELECT payload FROM records ORDER BY seq'):
            yield json.loads(payload)
