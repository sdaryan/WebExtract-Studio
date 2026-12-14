import asyncio
import csv
from dataclasses import replace
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from webextract.backup import backup, restore
from webextract.demo import example, site
from webextract.engine import run
from webextract.library import Library
from webextract.model import Column, Limits, Project
from webextract.output import export
from webextract.rules import convert
from webextract.schedule import Queue
from webextract.storage import Store


class Phase3(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.lib = Library(self.root)
        self.addCleanup(self.lib.db.close)
        self.project = Project.parse(example('http://127.0.0.1'))
        self.key = self.lib.save(self.project, False)

    def test_queue_restart_missed_overlap(self):
        q = Queue(self.lib.db)
        a = q.add(self.key, 100, 60)
        b = q.add(self.key, 100)
        self.assertEqual(q.poll(100, True), (a,self.key))
        self.assertIsNone(q.poll(101, True))
        q = Queue(self.lib.db)
        q.recover()
        self.assertEqual(q.poll(350, True), (b,self.key))
        self.assertEqual(q.rows()[1][4:], ('scheduled', 4, 'interrupted'))
        self.assertIsNone(q.poll(400, True))
        q.finish(b, 'completed')
        self.assertEqual(q.poll(400, True), (a,self.key))
        q.finish(a, 'completed')
        self.assertTrue(q.change(a,'disabled'))
        self.assertIsNone(q.poll(460,True))
        self.assertTrue(q.change(a,'scheduled'))
        self.assertTrue(q.change(a,'cancelled'))
        q.add(self.key, 500)
        self.assertIsNone(q.poll(520,True))
        self.assertEqual(q.rows()[0][4:6],('missed',1))
        self.assertEqual(self.lib.db.execute('SELECT sum(count) FROM skipped').fetchone()[0],5)

    def test_transform(self):
        col = Column('n','td',rule='number',empty='ندارد')
        self.assertEqual(convert(col, '۱٬۲۰۰٫۵'),1200.5)
        self.assertEqual(convert(col, ''),'ندارد')
        self.assertEqual(convert(replace(col,rule='space'),' الف   ب\tج '),'الف ب ج')
        self.assertEqual(convert(replace(col,rule='date'),'۲۰۲۴/۲/۲۹'),'2024-02-29')
        for rule, raw in [('date','2025/2/29'),('number','1,2'),('raw', None)]:
            with self.assertRaises(ValueError):
                convert(replace(col,rule=rule),raw)

    def test_excel_and_backup(self):
        dest = self.lib.destination()
        dest.mkdir(parents=True)
        store = Store(dest/'run.sqlite3')
        self.addCleanup(store.db.close)
        ev, *_ = store.start(self.project,False,False)
        rows = [['001','سیب','https://example.org/a'],['002','=1+2',''],['003','\t @SUM(1)','']]
        result = store.ingest(self.project,rows,ev,None,[])
        store.log(replace(result, state='completed'))
        export(dest,self.project,store,result)
        self.lib.remember(self.key,dest)
        with ZipFile(dest/'records.xlsx') as z:
            sheet = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
            self.assertFalse(sheet.findall('.//{*}f'))
            self.assertFalse(sheet.findall('.//{*}hyperlink'))
            self.assertEqual([e.text for e in sheet.findall('.//{*}t')][3:8],['001','سیب','https://example.org/a','002','=1+2'])
        with (dest/'records.csv').open(encoding='utf-8-sig',newline='') as f:
            data = list(csv.reader(f))
            self.assertEqual(data[2][1],"'=1+2")
            self.assertTrue(data[3][1].startswith("'"))
        (dest/'cookies.txt').write_text('SENTINEL')
        path = self.root/'copy.json'
        backup(self.lib,path)
        self.assertNotIn('datasets',path.read_text())
        other = Library(self.root/'other')
        self.addCleanup(other.db.close)
        self.assertIsNone(restore(other,path))
        self.assertEqual(other.load(1,None),self.project)
        path = self.root/'full.json'
        backup(self.lib,path,True)
        self.assertNotIn('SENTINEL',path.read_text())
        out = restore(other,path)
        self.assertEqual(len(other.projects()),1)
        self.assertIn('سیب',next(out.glob('*.jsonl')).read_text('utf8'))
        damaged = json.loads(path.read_text('utf8'))
        damaged['projects'][0]['datasets'] = {}
        path.write_text(json.dumps(damaged))
        with self.assertRaises(ValueError):
            restore(other,path)
        self.assertEqual(len(other.projects()),1)
        path.write_text('{"format":"webextract","version":2,"projects":[]}')
        with self.assertRaises(ValueError):
            restore(other,path)
        self.lib.save(replace(self.project,start_url='http://127.0.0.1/a?password=SENTINEL'),False)
        with self.assertRaises(ValueError):
            backup(self.lib,self.root/'unsafe')
        self.assertFalse((self.root/'unsafe').exists())

    def test_structure_type_and_cardinality(self):
        with site() as s:
            p = Project.parse(example(s.url))
            for i,c in enumerate([Column('title','td'), Column('title','a',rule='number'),Column('title','.absent')]):
                spec = replace(p,columns=(p.columns[0],c),max_pages=1)
                e = asyncio.run(run(spec,self.root/str(i),limits=Limits(interval=.05)))
                self.assertEqual((e.mismatches,e.invalid,e.new),(2,2,0))

    def test_cancel_resume_and_mismatched_project(self):
        with site() as s:
            p = Project.parse(example(s.url))
            folder = self.root/'run'
            stop = asyncio.Event()
            lim = Limits(interval=.06)
            def watch(event):
                if event.state=='page':
                    stop.set()
            e = asyncio.run(run(p,folder,limits=lim,cancel=stop,on_event=watch))
            self.assertEqual((e.state,e.pages,e.new),('cancelled',1,2))
            with self.assertRaises(ValueError):
                asyncio.run(run(replace(p,row='td'),folder,resume=True))
            e = asyncio.run(run(p,folder,limits=lim,resume=True))
            self.assertEqual((e.state,e.pages,e.new,e.duplicate),('completed',2,3,1))
            self.assertEqual(s.hits['/one'],1)
            records = (folder/'records.jsonl').read_text('utf8').splitlines()
            self.assertEqual([json.loads(r)['sku'] for r in records],['A','B','C'])
            with self.assertRaises(ValueError):
                asyncio.run(run(p,folder,resume=True))

    def test_process_exit_and_cli_resume(self):
        with site() as s:
            spec = self.root/'project.json'
            spec.write_text(json.dumps(example(s.url)))
            out = self.root/'crash'
            # Force process termination immediately after SQLite commit, before exports.
            code = '''import asyncio, json, os, sys
from pathlib import Path
from webextract.engine import run
from webextract.model import Project
p = Project.parse(json.loads(Path(sys.argv[1]).read_text()))
asyncio.run(run(p, Path(sys.argv[2]), on_event=lambda e: os._exit(73) if e.state=='page' else None))'''
            killed = subprocess.run([sys.executable,'-c',code,str(spec),str(out)],timeout=40,
                                    stderr=subprocess.DEVNULL)
            self.assertEqual(killed.returncode,73)
            self.assertFalse((out/'records.jsonl').exists())
            db = sqlite3.connect(out/'run.sqlite3')
            self.assertEqual(db.execute('SELECT count(*) FROM records').fetchone(),(2,))
            db.close()
            cmd = [sys.executable,'-m','webextract','run',str(spec),'--out',str(out),'--resume','--interval','.06']
            result = subprocess.run(cmd, capture_output=True, check=True,timeout=40)
            self.assertEqual(json.loads(result.stdout.splitlines()[-1])['new'],3)
            self.assertEqual(s.hits['/one'],1)
            self.assertEqual([json.loads(r)['sku'] for r in (out/'records.jsonl').read_text('utf8').splitlines()],['A','B','C'])

    def test_checkpoint_rollback(self):
        db = Store(self.root/'rollback.db')
        self.addCleanup(db.db.close)
        e, *_ = db.start(self.project,False,False)
        db.db.execute("CREATE TRIGGER fail BEFORE INSERT ON events BEGIN SELECT RAISE(ABORT,'test'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            db.ingest(self.project,[['A','a','']],e,None,['one'])
        self.assertEqual(list(db.records()),[])
        self.assertEqual(db.start(self.project,True,False)[1],self.project.start_url)
