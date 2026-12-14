from dataclasses import dataclass
from math import isfinite
from urllib.parse import urlsplit
import re


class Stop(Exception):
    """Fixed public reason code for a controlled run termination."""


def require(condition, field):
    if not condition:
        raise ValueError(f'Invalid {field}')


def text(value):
    return isinstance(value, str) and bool(value.strip())


@dataclass(frozen=True)
class Column:
    name: str
    css: str
    kind: str = 'text'
    rule: str = 'raw'
    empty: str = ''

    def __post_init__(self):
        require(text(self.name) and re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*', self.name), 'column name')
        require(self.rule in ('raw', 'space', 'number', 'date') and isinstance(self.empty, str), 'rule')
        require(self.kind != 'link' or self.rule == 'raw', 'link rule')
        require(text(self.css) and self.kind in ('text', 'link'), 'column')


@dataclass(frozen=True)
class Project:
    version: int
    start_url: str
    domains: tuple[str, ...]
    row: str
    columns: tuple[Column, ...]
    key: tuple[str, ...]
    max_pages: int
    pagination: str = 'single'
    next_css: str | None = None

    @classmethod
    def parse(cls, data):
        for field in ('columns', 'domains', 'key'):
            require(isinstance(data[field], list), field)
        return cls(**{**data, 'domains': tuple(data['domains']), 'key': tuple(data['key']),
                      'columns': tuple(Column(**c) for c in data['columns'])})

    def __post_init__(self):
        require(type(self.version) is int and self.version == 1, 'version')
        require(text(self.row) and text(self.start_url), 'row/start_url')
        require(self.domains and all(text(h) and re.fullmatch(r'[a-z0-9.-]+', h)
                                     for h in self.domains), 'domains')
        require(type(self.max_pages) is int and self.max_pages >= 1, 'max_pages')
        names = {c.name for c in self.columns}
        require(len(names) == len(self.columns), 'duplicate column')
        require(self.key and set(self.key) <= names and len(set(self.key)) == len(self.key), 'key')
        require(self.pagination == 'single' or
                (self.pagination == 'next' and text(self.next_css)), 'pagination')
        self.check(self.start_url)

    def check(self, url):
        try:
            u = urlsplit(url)
            if any(re.sub(r'%2e', '.', segment, flags=re.I) in ('.', '..') for segment in u.path.split('/')):
                raise Stop('ambiguous_path')
            if (u.scheme not in ('http', 'https') or u.hostname not in self.domains
                    or u.username is not None or '\\' in url or u.port == 0
                    or any(ord(x) <= 32 for x in url)):
                raise Stop('domain_denied')
            return u
        except ValueError:
            raise Stop('invalid_url') from None


@dataclass(frozen=True)
class Limits:
    interval: float = 1.0
    concurrency: int = 1
    timeout: float = 20.0
    retries: int = 2
    backoff: float = 0.5

    def __post_init__(self):
        for n in (self.interval, self.timeout, self.backoff):
            require(isfinite(n) and n > 0, 'timing')
        require(type(self.concurrency) is int and self.concurrency >= 1, 'concurrency')
        require(type(self.retries) is int and 0 <= self.retries <= 5, 'retries')


@dataclass(frozen=True)
class Event:
    state: str
    pages: int = 0
    new: int = 0
    duplicate: int = 0
    invalid: int = 0
    retries: int = 0
    reason: str = ''
    mismatches: int = 0
