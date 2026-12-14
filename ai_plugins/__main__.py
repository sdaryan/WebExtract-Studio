import argparse
from importlib import import_module
import json
from pathlib import Path
from tempfile import TemporaryFile

from . import Client


def process(source, target, field, plugin, ask):
    # Stage first so service or validation errors leave no misleading final file.
    with source.open(encoding='utf-8-sig') as rows, TemporaryFile('w+', encoding='utf8') as tmp:
        for line in rows:
            row = json.loads(line)
            if not isinstance(row, dict) or 'ai_label' in row:
                raise ValueError('Invalid row or existing label')
            value = row[field]
            if not isinstance(value, str) or len(value) > 4096:
                raise ValueError('Expected a short string')
            label = plugin(value, ask)
            if not isinstance(label, str) or not label.strip() or len(label) > 512:
                raise ValueError('Invalid label')
            row['ai_label'] = label.strip()
            print(json.dumps(row, ensure_ascii=False), file=tmp)
        tmp.seek(0)
        with target.open('x', encoding='utf8') as out:
            out.writelines(tmp)


def main():
    p = argparse.ArgumentParser(description='Label one authorized field per JSONL row')
    p.add_argument('source', type=Path)
    p.add_argument('target', type=Path)
    p.add_argument('--field', required=True)
    p.add_argument('--plugin', default='example_plugin')
    p.add_argument('--provider', choices=['ollama', 'huggingface', 'openai', 'claude'], default='ollama')
    p.add_argument('--model', required=True)
    p.add_argument('--allow-remote', action='store_true')
    args = p.parse_args()
    if not args.plugin.isidentifier() or args.plugin.startswith('_') or args.target.exists():
        p.error('Use a trusted local module name and a new output path')
    try:
        client = Client(args.provider, args.model, args.allow_remote)
        plugin = import_module('.' + args.plugin, package='ai_plugins')
        process(args.source, args.target, args.field, plugin.enrich, client.ask)
    except Exception as error:
        p.exit(1, f'{type(error).__name__}: check provider, consent, plugin, fields and files\n')


if __name__ == '__main__':
    main()
