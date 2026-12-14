"""Only this module sends HTTP. Redirects never use the client's implicit follow."""
import asyncio
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import re
from time import monotonic
from urllib.parse import urljoin, urldefrag
from protego import Protego

from playwright.async_api import Error as PlaywrightError
from .model import Stop

AGENT = 'WebExtractStudio'
REDIRECT = {301, 302, 303, 307, 308}
TEMPORARY = {408, 425, 429, 500, 502, 503, 504}


def retry_after(value):
    if not value:
        return 0
    if value.isascii() and value.isdecimal():
        return float(value)
    try:
        return max(0, (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds())
    except (TypeError, ValueError, OverflowError):
        return 0


def challenge(html):
    return bool(re.search(r'\bcaptcha\b|g-recaptcha|h-captcha|cf-turnstile|verify you are human|'
                          r'<title[^>]*>[^<]*just a moment|'
                          r'(?:id|class|name)=["\'][^"\']*captcha', html, re.I))


class Network:
    def __init__(self, client, project, limits, retry):
        self.client, self.project, self.limits, self.retry = client, project, limits, retry
        self.slots = asyncio.Semaphore(limits.concurrency)
        self.ready, self.delays, self.robots = {}, {}, {}

    async def request(self, url):
        host = self.project.check(url).hostname
        for attempt in range(self.limits.retries + 1):
            wait = 0
            async with self.slots:
                now = monotonic()
                start = max(now, self.ready.get(host, now))
                self.ready[host] = start + max(self.limits.interval, self.delays.get(host, 0))
                await asyncio.sleep(start - now)
                try:
                    response = await self.client.get(url, max_redirects=0, max_retries=0,
                                                     timeout=self.limits.timeout * 1000)
                    try:
                        status, headers = response.status, response.headers
                        body = await response.body()
                    finally:
                        await response.dispose()
                except PlaywrightError:
                    reason = 'network_error'
                else:
                    if status in (401, 403, 407, 451):
                        raise Stop(f'access_denied_{status}')
                    if status not in REDIRECT and 'html' in headers.get('content-type', '').lower():
                        html = body.decode('utf-8', 'replace')
                        if re.search(r'(?:^|<(?:title|h1)[^>]*>)\s*(?:access denied|forbidden)\b', html, re.I):
                            raise Stop('access_denied')
                        if challenge(html):
                            raise Stop('captcha_or_challenge')
                    if status not in TEMPORARY:
                        return status, headers, body
                    reason = f'http_{status}'
                    wait = retry_after(headers.get('retry-after'))
            if attempt == self.limits.retries:
                raise Stop(reason)
            self.retry(reason)
            await asyncio.sleep(max(wait, self.limits.backoff * 2 ** attempt))

    async def permissions(self, url):
        u = self.project.check(url)
        origin = f'{u.scheme}://{u.netloc}'
        if origin not in self.robots:
            target = origin + '/robots.txt'
            for _ in range(6):
                status, headers, data = await self.request(target)
                if status in REDIRECT and headers.get('location'):
                    target = urljoin(target, headers['location'])
                    v = self.project.check(target)
                    if (v.scheme, v.netloc) != (u.scheme, u.netloc):
                        raise Stop('robots_redirect')
                    continue
                if status in (404, 410):
                    rules = Protego.parse('')
                elif status == 200 and not data.lstrip().startswith(b'<'):
                    rules = Protego.parse(data.decode('utf-8-sig', 'replace'))
                else:
                    raise Stop('robots_unavailable')
                break
            else:
                raise Stop('robots_redirect_limit')
            self.robots[origin] = rules
            delay = rules.crawl_delay(AGENT) or 0
            rate = rules.request_rate(AGENT)
            if rate and rate.requests > 0:
                delay = max(delay, rate.seconds / rate.requests)
            self.delays[u.hostname] = max(delay, self.delays.get(u.hostname, 0))
            self.ready[u.hostname] = max(self.ready[u.hostname], monotonic() + delay)
        if not self.robots[origin].can_fetch(url, AGENT):
            raise Stop('robots_denied')

    async def document(self, url):
        for _ in range(11):
            url = urldefrag(url).url
            await self.permissions(url)
            status, headers, body = await self.request(url)
            if status in REDIRECT and headers.get('location'):
                url = urljoin(url, headers['location'])
                self.project.check(url)
                await asyncio.sleep(retry_after(headers.get('retry-after')))
                continue
            if not 200 <= status < 300:
                raise Stop(f'http_{status}')
            mime = headers.get('content-type', 'text/html')
            if not mime.lower().startswith('text/html'):
                raise Stop('not_html')
            return url, mime, body
        raise Stop('redirect_limit')
