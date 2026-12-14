import csv
from dataclasses import asdict
import json
from tempfile import TemporaryDirectory
import unicodedata
import xlsxwriter
from pathlib import Path


def safe(value):
    if isinstance(value, str):
        for char in value:
            if char.isspace() or unicodedata.category(char) in ('Cf', 'Cc'):
                continue
            if unicodedata.normalize('NFKC', char) in ('=', '+', '-', '@'):
                return "'" + value
            break
    return value


def export(folder, project, store, report, *, streaming=True):
    try:
        _export(folder, project, store, report, streaming)
    except xlsxwriter.exceptions.XlsxWriterException as exc:
        raise OSError('Excel export failed') from exc


def _export(folder, project, store, report, streaming):
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        options = dict(constant_memory=streaming, tmpdir=tmp, strings_to_urls=False, strings_to_formulas=False)
        with xlsxwriter.Workbook(stage / 'records.xlsx', options) as book, \
                (stage / 'records.csv').open('w', newline='', encoding='utf-8-sig') as csvfile, \
                (stage / 'records.jsonl').open('w', encoding='utf-8') as lines:
            names = [c.name for c in project.columns]
            sheet = book.add_worksheet('داده')
            sheet.right_to_left()
            sheet.freeze_panes(1, 0)
            sheet.set_column(0, len(names)-1, 24)
            writer = csv.writer(csvfile)
            writer.writerow(names)
            if sheet.write_row(0, 0, names):
                raise ValueError('xlsx columns')
            for i, record in enumerate(store.records(), 1):
                lines.write(json.dumps(record, ensure_ascii=False) + '\n')
                writer.writerow(safe(record[k]) for k in names)
                for j, key in enumerate(names):
                    v = record[key]
                    if isinstance(v, str) or len(str(v)) > 15:
                        result = sheet.write_string(i, j, str(v))
                    else:
                        result = sheet.write_number(i, j, v)
                    if result:
                        raise ValueError('xlsx limit')
        (stage / 'summary.json').write_text(json.dumps(asdict(report), indent=2) + '\n', encoding='utf-8')
        for path in stage.iterdir():
            path.replace(folder / path.name)
