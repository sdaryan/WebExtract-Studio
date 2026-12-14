from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from contextlib import contextmanager
from time import monotonic
from collections import Counter


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        hits = self.server.hits
        hits[self.path] += 1
        self.server.times.append((self.path, monotonic()))
        if self.path == '/robots.txt':
            return self.send(200, 'User-agent: *\nDisallow: /private\n', 'text/plain')
        if self.path == '/inside':
            return self.send(302, '', Location='/one')
        if self.path == '/forbidden-redirect':
            return self.send(302, '', Location='/private')
        if self.path == '/redirect':
            return self.send(302, '', Location=f'http://localhost:{self.server.server_port}/private')
        if self.path == '/blocked':
            return self.send(403, 'Forbidden')
        if self.path == '/denial':
            return self.send(200, '<title>Access denied</title>')
        if self.path == '/captcha':
            return self.send(200, '<div class="g-recaptcha">Verify you are human</div>')
        if self.path == '/busy' or (self.path == '/two' and hits[self.path] == 1):
            return self.send(503, 'Temporary', **{'Retry-After': '1'})
        if self.path in {f'/bench/{i}' for i in range(6)}:
            i = int(self.path[-1])
            rows = [(f'{i}-{n}', f'کالا {i}-{n}') for n in range(1500)]
            nav = f'<a id="next" href="/bench/{i+1}">Next</a>' if i < 5 else ''
        elif self.path == '/external-next':
            rows = [('A', 'Apple')]
            nav = f'<a id="next" href="http://localhost:{self.server.server_port}/one">Next</a>'
        elif self.path == '/one':
            rows = [('A', 'سیب'), ('B', 'Pear')]
            nav = '<form action="/two"><button id="next">Next</button></form>'
        elif self.path == '/two':
            rows = [('B', 'Pear'), ('C', 'Peach'), ('', 'Missing key')]
            nav = ''
        else:
            return self.send(404, 'Not found')
        body = ''.join(f'<tr><td class="sku">{key}</td><td><a href="/item/{key}">{label}</a></td></tr>'
                       for key, label in rows)
        style = ('<style>body{font:20px sans-serif;margin:60px auto;width:75%}'
                 'table{width:100%;border-collapse:collapse}td{padding:16px;border:1px solid #9db4c8}'
                 'tr:nth-child(even){background:#edf8fa}button{margin-top:20px;padding:10px}</style>')
        self.send(200, '<!doctype html><meta charset="utf-8">' + style + '<table>' + body + '</table>' + nav)

    def send(self, status, body, mime='text/html', **headers):
        data = body.encode()
        self.send_response(status)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)


@contextmanager
def site():
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        server.hits, server.times = Counter(), []
        server.url = f'http://127.0.0.1:{server.server_port}'
        thread = Thread(target=server.serve_forever, args=(0.03,), daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


def example(base):
    return dict(version=1, start_url=base + '/one', domains=['127.0.0.1'], row='tr',
                columns=[dict(name='sku', css='.sku'), dict(name='title', css='a'),
                         dict(name='url', css='a', kind='link')], key=['sku'],
                max_pages=4, pagination='next', next_css='#next')
