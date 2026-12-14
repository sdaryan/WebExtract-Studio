"""Linux benchmark: python tests/bench.py [buffered|stream]."""
import asyncio
from pathlib import Path
import resource
import sys
import tempfile
import time
import tracemalloc
from webextract import engine, demo, output
from webextract.model import Limits, Project

mode = sys.argv[1]
assert mode in ('stream', 'buffered')


def measure(*args):
    tracemalloc.start()
    start = time.perf_counter()
    output.export(*args, streaming=mode == 'stream')
    print(mode, 'export seconds, peak Python MiB:', round(time.perf_counter()-start, 3),
          round(tracemalloc.get_traced_memory()[1]/2**20, 3))
    tracemalloc.stop()


engine.export = measure
with tempfile.TemporaryDirectory() as tmp, demo.site() as server:
    p = Project.parse(dict(demo.example(server.url), start_url=server.url+'/bench/0', max_pages=6))
    start = time.perf_counter()
    report = asyncio.run(engine.run(p, Path(tmp)/'run', limits=Limits(interval=.06)))
    print(report, 'total seconds, process peak RSS MiB:', round(time.perf_counter()-start, 3),
          round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024, 3))
    assert (report.state, report.pages, report.new) == ('completed', 6, 9000)
