import io
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import tomllib
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from ai_plugins import Client, NoRedirect
from ai_plugins.__main__ import process
from ai_plugins.example_plugin import enrich
from tools.check_secrets import PATTERNS

ROOT = Path(__file__).resolve().parents[1]


class Repository(unittest.TestCase):
    def test_provider_formats_and_consent(self):
        for provider in ('openai', 'claude'):
            with self.assertRaises(ValueError):
                Client(provider, 'model')
        responses = {'openai': {'choices': [{'message': {'content': 'OK'}}]},
                     'claude': {'content': [{'text': 'OK'}]},
                     'ollama': {'message': {'content': 'OK'}}}
        responses['huggingface'] = responses['openai']
        with patch.dict('os.environ', OPENAI_API_KEY='fake', ANTHROPIC_API_KEY='fake'):
            for provider, payload in responses.items():
                client = Client(provider, 'model', allow_remote=True)
                with patch.object(client.transport, 'open', return_value=io.BytesIO(json.dumps(payload).encode())) as send:
                    self.assertEqual(client.ask('test'), 'OK')
                    self.assertEqual(send.call_args.args[0].full_url, client.url)
                    self.assertEqual(send.call_args.kwargs['timeout'], 30)
        self.assertIsNone(NoRedirect().redirect_request(None))

    def test_field_isolation_and_existing_output(self):
        with TemporaryDirectory() as tmp:
            src, dst = Path(tmp)/'in', Path(tmp)/'out'
            original = '{"title":"سیب","private":"HIDDEN"}\n'
            src.write_text(original, encoding='utf8')
            prompts = []
            process(src, dst, 'title', enrich, lambda prompt: prompts.append(prompt) or 'fruit')
            self.assertNotIn('HIDDEN', prompts[0])
            self.assertIn('سیب', prompts[0])
            self.assertEqual(json.loads(dst.read_text('utf8'))['ai_label'], 'fruit')
            self.assertEqual(src.read_text('utf8'), original)
            with self.assertRaises(FileExistsError):
                process(src, dst, 'title', enrich, lambda _: 'other')
            with self.assertRaises(KeyError):
                process(src, Path(tmp)/'missing', 'absent', enrich, lambda _: 'other')
            self.assertFalse((Path(tmp)/'missing').exists())

    def test_docs(self):
        main = (ROOT/'README.md').read_text('utf8')
        for lang in 'fa zh es ar ru fr de ja pt hi'.split():
            name = f'docs/i18n/README.{lang}.md'
            self.assertIn(name, main)
            page = (ROOT/name).read_text('utf8')
            self.assertIn('Disclaimer & Commercial Use Notice', page)
            self.assertIn('webextract demo', page)
        ET.parse(ROOT/'docs/assets/architecture.svg')
        for doc in [*ROOT.glob('*.md'), *ROOT.glob('docs/**/*.md')]:
            for link in re.findall(r'\]\(([^)]+)\)', doc.read_text('utf8')):
                if not link.startswith(('https:', 'http:', '#')):
                    self.assertTrue((doc.parent/link.split('#')[0]).exists(), (doc.name, link))

    def test_candidate_metadata_and_scanner(self):
        package = json.loads((ROOT/'package.json').read_text('utf8'))
        project = tomllib.loads((ROOT/'pyproject.toml').read_text('utf8'))['project']
        for key in ('name', 'version'):
            self.assertEqual(project[key], package[key])
        self.assertTrue((ROOT/package['bin'][package['name']]).is_file())
        self.assertTrue(PATTERNS.search(b'password=' + b'x'*12))
        self.assertTrue(PATTERNS.search(b'ghp_' + b'x'*36))
        self.assertFalse(PATTERNS.search(b'OPENAI_API_KEY=\n'))
