"""Shared preview and ingestion rules. Dates are Gregorian ISO strings."""
from datetime import date
import math
import re
from urllib.parse import urlsplit


def convert(column, value):
    if not isinstance(value, str):
        raise ValueError('cardinality')
    if not value.strip():
        return column.empty
    if column.kind == 'link':
        u = urlsplit(value)
        if u.scheme not in ('http', 'https') or not u.hostname or u.username is not None:
            raise ValueError('link')
    if column.rule == 'space':
        return ' '.join(value.split())
    if column.rule == 'number':
        s = value.strip().replace('٬', ',').replace('٫', '.')
        if not re.fullmatch(r'[+-]?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?', s):
            raise ValueError('number')
        s = s.replace(',', '')
        n = float(s) if '.' in s else int(s)
        if isinstance(n, float) and not math.isfinite(n):
            raise ValueError('range')
        return n
    if column.rule == 'date':
        if not re.fullmatch(r'\d{4}[-/]\d{1,2}[-/]\d{1,2}', value.strip()):
            raise ValueError('date')
        return date(*map(int, re.split('[-/]', value))).isoformat()
    return value
