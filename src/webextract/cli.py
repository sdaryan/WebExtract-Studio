import argparse
import asyncio
from contextlib import nullcontext
from dataclasses import asdict
import json
from pathlib import Path
import sqlite3
import sys

from .demo import example, site
from .model import Limits, Project, Stop
from .engine import run


def main():
    parser = argparse.ArgumentParser(prog='webextract', description='Extract authorized HTTP(S) HTML tables')
    cmds = parser.add_subparsers(dest='cmd', required=True)
    for name, help_text in [('demo', 'run a local deterministic fixture'), ('run', 'load a v1 JSON project')]:
        p = cmds.add_parser(name, help=help_text)
        if name == 'run':
            p.add_argument('project', type=Path)
        p.add_argument('--out', required=True, type=Path, help='new run directory (must not exist)')
        p.add_argument('--resume', action='store_true', help='continue an interrupted --out directory')
        p.add_argument('--interval', type=float, default=0.1 if name == 'demo' else 1, help='seconds per host')
        p.add_argument('--concurrency', type=int, default=1, help='in-flight request ceiling')
        p.add_argument('--timeout', type=float, default=20, help='seconds per request or browser action')
        p.add_argument('--retries', type=int, default=2)
        p.add_argument('--backoff', type=float, default=0.5, help='initial retry delay in seconds')
    args = parser.parse_args()
    try:
        limits = Limits(args.interval, args.concurrency, args.timeout, args.retries, args.backoff)
        with site() if args.cmd == 'demo' else nullcontext() as server:
            data = example(server.url) if server else json.loads(args.project.read_text(encoding='utf-8-sig'))
            project = Project.parse(data)
            report = asyncio.run(run(project, args.out, limits=limits, resume=args.resume, demo=bool(server),
                                     on_event=lambda e: print(json.dumps(asdict(e)), flush=True)))
            return 0 if report.state == 'completed' else 1
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError, KeyError, TypeError, Stop, sqlite3.Error) as exc:
        print(f'{type(exc).__name__}: check project, checkpoint and output path', file=sys.stderr)
        return 2
