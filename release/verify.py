"""Shared release checks: exact paths, fresh extraction, content verification."""
import csv
from hashlib import file_digest
import json
from pathlib import PureWindowsPath
import shutil
import stat
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED


def digest(file):
    with file.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def check_names(names, *, source=False):
    repo_metadata = {'.env.example', '.gitignore', '.gitattributes', '.github/GUIDE.md',
                     '.github/ISSUE_TEMPLATE/bug_report.md', '.github/ISSUE_TEMPLATE/feature_request.md',
                     '.github/PULL_REQUEST_TEMPLATE.md', '.github/workflows/README.md',
                     '.github/workflows/ci.yml', '.github/workflows/release.yml'}
    seen = set()
    forbidden = {'runs', 'logs', 'cookies', 'history', 'login data', 'local state', 'user data',
                 'profile', 'profiles', 'venv', '__pycache__', 'secrets', 'credentials', 'passwords',
                 'records.jsonl', 'records.xlsx', 'records.csv', 'summary.json', 'desktop.lock'}
    for name in names:
        key = name.casefold()
        parts = key.split('/')
        if (key in seen or any(c in name for c in '\\:*?"<>|{}') or
                any(ord(c) < 32 for c in name) or PureWindowsPath(name).is_reserved() or
                any(not p or (p.startswith('.') and not (source and name in repo_metadata)) or
                    p.endswith((' ', '.')) or p in forbidden for p in parts) or
                key.endswith(('.log', '.env', '.sqlite', '.sqlite3', '.db', '.pem', '.key', '.pfx', '.p12', '.har'))):
            raise ValueError('unsafe or duplicate file: ' + name)
        seen.add(key)
    if not seen:
        raise ValueError('empty release')


def inventory(root, names, *, source=False):
    check_names(names, source=source)
    result = {}
    for name in sorted(names):
        file = root/name
        current = file
        while current != root:
            info = current.lstat()
            if current.is_symlink() or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError('link in release')
            current = current.parent
        if not file.is_file():
            raise ValueError('not a file')
        result[name] = digest(file)
    return result


def archive(root, names, target, extracted, *, source=False):
    hashes = inventory(root, names, source=source)
    with ZipFile(target, 'x', compression=ZIP_DEFLATED, compresslevel=6) as z:
        for name in hashes:
            z.write(root/name, name)
    extracted.mkdir()
    with ZipFile(target) as z:
        if z.namelist() != list(hashes) or z.testzip() is not None:
            raise ValueError('ZIP directory/CRC mismatch')
        for name in hashes:
            dst = extracted/name
            dst.parent.mkdir(parents=True, exist_ok=True)
            with z.open(name) as src, dst.open('xb') as out:
                shutil.copyfileobj(src, out)
    if inventory(extracted, list(hashes), source=source) != hashes:
        raise ValueError('extracted bytes differ')


def verify_demo(folder):
    report = json.loads((folder/'summary.json').read_text('utf8'))
    with (folder/'records.csv').open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    data = [json.loads(line) for line in (folder/'records.jsonl').read_text('utf8').splitlines()]
    with ZipFile(folder/'records.xlsx') as z:
        sheet = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
        if z.testzip() or len(sheet.findall('.//{*}row')) != 4 or 'سیب' not in ''.join(sheet.itertext()):
            raise ValueError('invalid demo workbook')
    if (report['state'], report['pages'], report['new']) != ('completed', 2, 3) or rows != data or len(rows) != 3:
        raise ValueError('demo mismatch')


def report(files, checksum):
    text = ''.join(f'{digest(p)}  {p.name}\n' for p in files)
    with checksum.open('x', encoding='ascii', newline='\n') as stream:
        stream.write(text)
    for path in [*files, checksum]:
        print(path, path.stat().st_size, digest(path))
