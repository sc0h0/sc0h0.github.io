"""One public homepage and one .com registry lookup. Never retain page contents."""
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, build_opener, HTTPRedirectHandler
from zoneinfo import ZoneInfo
import json
import time
import sys
import subprocess

DOMAIN = 'scotthorvath.com'
RDAP = 'https://rdap.verisign.com/com/v1/domain/'
LOG = Path(__file__).resolve().parents[1] / '_data' / 'scott_watch.json'
AGENT = 'ScottHorvathDomainWatch/1.0 (+https://www.horvathscott.com/2026/scott-horvath/)'
ERRORS = (ValueError, OSError, URLError, TimeoutError)


class Redirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlparse(newurl)
        if (target.scheme != 'https' or target.netloc.lower() not in
                {DOMAIN, 'www.' + DOMAIN, 'www.statefarm.com', 'statefarm.com'}
                or target.path.startswith('/quote/') or req.full_url.startswith(RDAP)):
            raise ValueError('Unexpected redirect')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def read(url):
    request = Request(url, headers={'User-Agent': AGENT, 'Cache-Control': 'no-cache'})
    try:
        response = build_opener(Redirects).open(request, timeout=20)
    except HTTPError as exc:
        response = exc
    with response:
        return response.status, response.headers.get_content_type(), response.read(2_000_000)


def lookup(domain):
    status, mime, raw = read(RDAP + domain)
    if mime not in ('application/rdap+json', 'application/json'):
        return 'unknown'
    if status == 404 and mime == 'application/rdap+json' and not raw.strip():
        return 'missing'
    data = json.loads(raw)
    if isinstance(data, dict):
        if status == 404 and data.get('errorCode') == 404:
            return 'missing'
        if (status == 200 and data.get('objectClassName') == 'domain'
                and str(data.get('ldhName')).lower() == domain):
            return 'registered'
    return 'unknown'


def registry():
    try:
        first = lookup(DOMAIN)
        if first != 'missing':
            return first
        # Rule out a generic 404 or a registry outage before notifying.
        time.sleep(20)
        if lookup('verisign.com') == 'registered' and lookup(DOMAIN) == 'missing':
            return 'possible'
    except ERRORS:
        pass
    return 'unknown'


class Homepage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = ''
        self.meta = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'title':
            self.in_title = True
        if tag == 'meta' and (attrs.get('property') == 'og:title' or attrs.get('name') == 'description'):
            self.meta.append(attrs.get('content') or '')

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def homepage():
    try:
        code, mime, body = read('https://' + DOMAIN + '/')
        if code != 200 or mime != 'text/html':
            return 'unknown'
        page = Homepage()
        page.feed(body.decode('utf-8', 'replace'))
        text = ' '.join(' '.join([page.title] + page.meta).lower().split())
        if not text or any(x in text for x in ['just a moment', 'access denied', 'captcha', 'verify you are human', 'request blocked']):
            return 'unknown'
        return 'agent' if 'scott horvath' in text and 'state farm' in text else 'other'
    except ERRORS:
        return 'unknown'


def record(force=False):
    now = datetime.now(ZoneInfo('Australia/Melbourne'))
    rows = json.loads(LOG.read_text()) if LOG.exists() else []
    today = now.date().isoformat()
    if not force and rows and rows[-1]['day'] == today and 'unknown' not in rows[-1].values():
        print('Already checked', today)
        return
    row = dict(day=today, time=now.strftime('%H:%M'), site=homepage(), registry=registry())
    print(row)
    if rows and rows[-1]['day'] == today:
        previous = rows.pop()
        for key in ('site', 'registry'):
            if row[key] == 'unknown':
                row[key] = previous[key]
    rows.append(row)
    LOG.write_text('[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n')


def signal(rows):
    # Use the first day of this availability episode for idempotent retries.
    start = None
    for row in rows:
        if row['registry'] == 'registered':
            start = None
        elif row['registry'] == 'possible' and not start:
            start = row['day']
    return start if rows[-1]['registry'] == 'possible' else None


def notify():
    rows = json.loads(LOG.read_text())
    start = signal(rows)
    if start:
        title = f'{DOMAIN} may be available — check now ({start})'
        repo = 'sc0h0/sc0h0.github.io'
        existing = subprocess.check_output(['gh', 'api', '--paginate',
            f'repos/{repo}/issues?state=all&per_page=100',
            '--jq', '.[].title'], text=True)
        if title not in existing.splitlines():
            body = (f'@sc0h0 Verisign returned no registration for {DOMAIN} twice. '
                    'Check with your registrar now. A registry lookup does not guarantee availability.\n\n'
                    f'[Registry lookup]({RDAP}{DOMAIN}) · [Daily log](https://www.horvathscott.com/2026/scott-horvath/)')
            subprocess.run(['gh','issue','create','-R',repo,'--assignee','sc0h0',
                            '--title',title,'--body',body],check=True)
    elif rows[-1]['registry'] == 'unknown':
        sys.exit('Registry unavailable. Recorded as unknown. No availability alert sent.')


if __name__ == '__main__':
    notify() if sys.argv[1:] == ['--notify'] else record(force=sys.argv[1:] == ['--refresh'])
