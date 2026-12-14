"""Portable, bounded JSON. No directory traversal, DB, schedule or browser state import."""
from dataclasses import asdict
import json
from pathlib import Path
import re
import shutil
from urllib.parse import unquote, urlsplit
from uuid import uuid4
from .model import Project, require

LIMIT = 16 * 1024 * 1024
PRIVATE = re.compile(r'password|passwd|passphrase|\bpwd\b|secret|cookie|session|token|authorization|api[_-]?key|رمز|گذرواژه', re.I)


def public(value):
    for _ in range(3):
        value = unquote(value)
    require(not PRIVATE.search(value), 'private field')
    for raw in re.findall(r'https?://[^\s"<>]+', value, re.I):
        u = urlsplit(raw)
        require(u.username is None and not u.query and not u.fragment, 'private URL')


def encode(data):
    raw = json.dumps(data, ensure_ascii=False, allow_nan=False)
    require(len(raw.encode()) <= LIMIT, 'backup size')
    public(raw)
    return raw


def backup(lib, path, datasets=False):
    items = []
    size = 0
    for key, spec, demo in lib.projects():
        item = dict(project=asdict(Project.parse(json.loads(spec))), demo=bool(demo))
        if datasets:
            item['datasets'] = []
            for _, owner, name in lib.history():
                if owner != key:
                    continue
                folder, event = lib.last_event(name)
                require(event.state not in ('running', 'page', 'retry') and event.reason != 'storage', 'unfinished run')
                source = folder / 'records.jsonl'
                if not source.exists() and not event.new:
                    continue
                require(not source.is_symlink() and not folder.is_symlink(), 'link')
                size += source.stat().st_size
                require(size <= LIMIT, 'size')
                with source.open(encoding='utf8') as f:
                    rows = [json.loads(row) for row in f]
                    require(len(rows) == event.new, 'incomplete data')
                    item['datasets'].append(rows)
        items.append(item)
    raw = encode(dict(format='webextract', version=1, projects=items))
    with Path(path).open('x', encoding='utf8') as f:
        f.write(raw)


def restore(lib, path):
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), 'file')
    with path.open('rb') as f:
        raw = f.read(LIMIT + 1)
    require(len(raw) <= LIMIT, 'size')
    data = json.loads(raw.decode('utf8'))
    encode(data)
    require(isinstance(data, dict) and set(data)=={'format','version','projects'} and
            data['format']=='webextract' and type(data['version']) is int and data['version']==1
            and isinstance(data['projects'],list), 'format')
    specs = []
    for item in data['projects']:
        require(isinstance(item, dict) and set(item) <= {'project','demo','datasets'}
                and isinstance(item.get('datasets', []), list), 'item')
        project = Project.parse(item['project'])
        demo = item['demo']
        require(type(demo) is bool and (not demo or project.start_url=='http://127.0.0.1/one'), 'demo')
        specs.append((project, demo, item.get('datasets', [])))
        for rows in specs[-1][2]:
            require(isinstance(rows, list), 'dataset')
            for row in rows:
                require(isinstance(row, dict) and set(row)=={c.name for c in project.columns}
                        and all(type(v) in (str, int, float) for v in row.values()), 'row')
    target = None
    try:
        with lib.db:
            for i, (project, demo, sets) in enumerate(specs):
                key = lib.insert(project, demo)
                for n, rows in enumerate(sets):
                    if target is None:
                        base = lib.root / 'restored'
                        require(not base.is_symlink(), 'link')
                        dest = base / uuid4().hex
                        dest.mkdir(parents=True, mode=0o700)
                        target = dest
                    with (target/f'{key}-{i}-{n}.jsonl').open('x', encoding='utf8') as f:
                        for row in rows:
                            f.write(json.dumps(row, ensure_ascii=False)+'\n')
    except Exception:
        if target:
            shutil.rmtree(target, ignore_errors=True)
        raise
    return target
