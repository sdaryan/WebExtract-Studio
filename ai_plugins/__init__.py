"""Opt-in, source-only JSONL post-processing; never invoked by the crawler."""
import json
import os
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Client:
    def __init__(self, provider, model, allow_remote=False):
        self.provider = provider
        self.model = model
        self.headers = {'Content-Type': 'application/json'}
        self.transport = build_opener(ProxyHandler({}), NoRedirect())
        if provider in ('openai', 'claude') and not allow_remote:
            raise ValueError('Remote processing requires --allow-remote')
        if provider == 'openai':
            self.url = 'https://api.openai.com/v1/chat/completions'
            self.headers['Authorization'] = 'Bearer ' + os.environ['OPENAI_API_KEY']
        elif provider == 'claude':
            self.url = 'https://api.anthropic.com/v1/messages'
            self.headers.update({'x-api-key': os.environ['ANTHROPIC_API_KEY'],
                                 'anthropic-version': '2023-06-01'})
        elif provider == 'ollama':
            self.url = 'http://127.0.0.1:11434/api/chat'
        elif provider == 'huggingface':
            self.url = 'http://127.0.0.1:8080/v1/chat/completions'
        else:
            raise ValueError('Unknown provider')

    def ask(self, prompt):
        body = {'model': self.model, 'messages': [{'role': 'user', 'content': prompt}]}
        if self.provider == 'ollama':
            body.update(stream=False, options={'num_predict': 96})
        elif self.provider == 'openai':
            body['max_completion_tokens'] = 96
        else:
            body['max_tokens'] = 96
        request = Request(self.url, data=json.dumps(body).encode(), headers=self.headers)
        with self.transport.open(request, timeout=30) as response:
            raw = response.read(1048577)
        if len(raw) > 1048576:
            raise ValueError('Oversized response')
        obj = json.loads(raw)
        if self.provider == 'claude':
            return obj['content'][0]['text']
        if self.provider == 'ollama':
            return obj['message']['content']
        return obj['choices'][0]['message']['content']
