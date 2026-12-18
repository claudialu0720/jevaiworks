"""Submit changes to the public GitHub Pages site using IndexNow."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser
from uuid import uuid4


HOST = 'jevaiworks.com'
ORIGIN = f'https://{HOST}'
KEY_FILE = 'becc6f987fdc456f9cc0b4bc52830f5b.txt'
ENDPOINT = 'https://api.indexnow.org/indexnow'
STATE_REF = 'refs/heads/codex/indexnow-state'
STATE_FILE = 'indexnow.json'
SITEMAP_NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
BATCH_SIZE = 10_000
USER_AGENT = 'Jevaiworks-IndexNow/1.0'
NOINDEX = re.compile(r'\b(?:noindex|none)\b', re.IGNORECASE)
MISSING = (404, 410)


def site_url(url):
    parts = urlsplit(url)
    return parts.scheme == 'https' and parts.netloc in (HOST, f'www.{HOST}')


def public_route(url):
    parts = urlsplit(url)
    segments = unquote(parts.path).lower().split('/')
    return (site_url(url) and not parts.query and not parts.fragment
            and not any(part.startswith('.') or part in {'drafts', 'preview', 'previews', '404.html'}
                        for part in segments))


class OffsiteRedirect(RuntimeError):
    pass


class SiteRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if req.get_method() == 'POST':
            return None
        if not site_url(newurl):
            raise OffsiteRedirect(f'{req.full_url} redirects outside the site')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class PageHead(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
        self.noindex = False
        self.in_body = False

    def handle_starttag(self, tag, attrs):
        if tag == 'body':
            self.in_body = True
        if self.in_body:
            return
        attrs = {name: value or '' for name, value in attrs}
        if tag == 'link' and 'canonical' in attrs.get('rel', '').lower().split():
            self.canonicals.append(attrs.get('href', '').strip())
        if tag == 'meta' and attrs.get('name', '').lower() in {'robots', 'bingbot', 'msnbot'}:
            self.noindex |= bool(NOINDEX.search(attrs.get('content', '')))


class LiveSite:
    def __init__(self):
        self.opener = build_opener(SiteRedirects())
        self.cache_buster = uuid4().hex
        self.robots = RobotFileParser()

    def fetch(self, url, *, fresh=True):
        if fresh:
            url = f'{url}?indexnow={self.cache_buster}'
        request = Request(url, headers={'User-Agent': USER_AGENT, 'Cache-Control': 'no-cache'})
        return self.opener.open(request, timeout=20)

    def verify_key(self):
        key_bytes = Path(KEY_FILE).read_bytes()
        key = key_bytes.decode('utf-8')
        if key != Path(KEY_FILE).stem or not re.fullmatch(r'[A-Za-z0-9-]{8,128}', key):
            raise ValueError('The IndexNow key must match the original key filename.')

        key_url = f'{ORIGIN}/{KEY_FILE}'
        with self.fetch(key_url, fresh=False) as response:
            media_type = response.headers.get_content_type()
            if (response.status != 200 or response.geturl() != key_url
                    or media_type != 'text/plain' or response.read() != key_bytes):
                raise ValueError(f'Public key verification failed for {key_url}.')
        print(f'Key verified at {key_url} (HTTP 200, text/plain, exact bytes).')
        return key

    def sitemap_urls(self):
        try:
            with self.fetch(f'{ORIGIN}/robots.txt') as response:
                self.robots.parse(response.read().decode('utf-8-sig').splitlines())
        except HTTPError as error:
            if error.code not in MISSING:
                raise
            self.robots.parse([])

        with self.fetch(f'{ORIGIN}/sitemap.xml') as response:
            sitemap = ET.fromstring(response.read())
        urls = [node.text.strip() for node in sitemap.findall(f'{SITEMAP_NS}url/{SITEMAP_NS}loc')
                if node.text and node.text.strip()]
        if sitemap.tag != f'{SITEMAP_NS}urlset' or not urls:
            raise ValueError('Expected a nonempty production sitemap URL set.')
        return list(dict.fromkeys(urls))

    def page(self, url):
        if not public_route(url) or not self.robots.can_fetch('Bingbot', url):
            return None
        try:
            with self.fetch(url) as response:
                destination = urlsplit(response.geturl())._replace(query='').geturl()
                if (response.status != 200 or not public_route(destination)
                        or urlsplit(destination).netloc != HOST
                        or not self.robots.can_fetch('Bingbot', destination)
                        or response.headers.get_content_type() != 'text/html'
                        or any(NOINDEX.search(tag) for tag in response.headers.get_all('X-Robots-Tag', []))):
                    return None
                body = response.read()
                head = PageHead()
                head.feed(body.decode(response.headers.get_content_charset() or 'utf-8'))
        except HTTPError as error:
            if error.code in MISSING:
                return None
            raise
        except OffsiteRedirect:
            return None

        # The legacy www and slashless policy canonicals redirect to the same page.
        if head.noindex or len(head.canonicals) != 1 or not head.canonicals[0]:
            return None
        canonical = urljoin(destination, head.canonicals[0])
        if (not public_route(canonical)
                or urlsplit(canonical).path.rstrip('/') != urlsplit(destination).path.rstrip('/')):
            return None
        return destination, hashlib.sha256(body).hexdigest()

    def submit(self, key, urls):
        payload = {'host': HOST, 'key': key, 'keyLocation': f'{ORIGIN}/{KEY_FILE}', 'urlList': urls}
        request = Request(ENDPOINT, data=json.dumps(payload).encode('utf-8'),
                          headers={'Content-Type': 'application/json; charset=utf-8', 'User-Agent': USER_AGENT})
        try:
            response = self.opener.open(request, timeout=30)
        except HTTPError as error:
            response = error
        with response:
            status = response.code
            message = response.read(1024).decode('utf-8', errors='replace')
            print(f'IndexNow HTTP {status} {response.reason} for {len(urls)} URL(s).')
            if message:
                print(f'IndexNow response body {message!r}')
        if status not in (200, 202):
            raise RuntimeError('IndexNow did not accept this batch. It remains eligible for a retry.')
        return status


def git(*args, data=None):
    return subprocess.check_output(['git', *args], input=data, text=True).strip()


def read_state():
    if not git('ls-remote', '--refs', 'origin', STATE_REF):
        return None, {}
    git('fetch', '--no-tags', 'origin', STATE_REF)
    revision = git('rev-parse', 'FETCH_HEAD')
    return revision, json.loads(git('show', f'{revision}:{STATE_FILE}'))


def save_state(revision, state, status):
    blob = git('hash-object', '-w', '--stdin', data=json.dumps(state, sort_keys=True, indent=2) + '\n')
    tree = git('mktree', data=f'100644 blob {blob}\t{STATE_FILE}\n')
    parents = ['-p', revision] if revision else []
    commit = git('commit-tree', tree, *parents, '-m', f'Record accepted IndexNow submissions (HTTP {status})')
    git('push', 'origin', f'{commit}:{STATE_REF}')
    return commit


def plan(site, previous):
    current = {}
    for url in site.sitemap_urls():
        page = site.page(url)
        if page:
            destination, fingerprint = page
            current[destination] = fingerprint
        else:
            print(f'Skipping non-indexable sitemap entry {url!r}.')
    if not current:
        raise ValueError('The sitemap contained no live, indexable HTML pages.')

    changes = {url: fingerprint for url, fingerprint in current.items() if previous.get(url) != fingerprint}
    for url in previous.keys() - current.keys():
        page = site.page(url)
        if not page or page[0] != url:
            changes[url] = None
    return changes


def main(dry_run):
    site = LiveSite()
    if dry_run:
        for url in sorted(plan(site, {})):
            print(url)
        return

    key = site.verify_key()
    revision, previous = read_state()
    changes = plan(site, previous)
    if not changes:
        print('No indexable URL changes to submit.')
        return

    urls = sorted(changes)
    for offset in range(0, len(urls), BATCH_SIZE):
        batch = urls[offset:offset + BATCH_SIZE]
        for url in batch:
            change = 'Removed' if changes[url] is None else 'Updated' if url in previous else 'Added'
            print(f'{change} {url}')
        status = site.submit(key, batch)
        for url in batch:
            if changes[url] is None:
                del previous[url]
            else:
                previous[url] = changes[url]
        revision = save_state(revision, previous, status)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true', help='List the live URLs an initial submission would include.')
    try:
        main(parser.parse_args().dry_run)
    except (OSError, ValueError, RuntimeError, ET.ParseError, subprocess.CalledProcessError) as error:
        sys.exit(f'IndexNow check failed. {error}')
