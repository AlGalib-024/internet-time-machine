import json
import re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit, quote
import io
import subprocess


def fetch_archive(url, timeout):
    try:
        return io.BytesIO(subprocess.check_output(
            ['curl', '-q', '-fs', '--max-time', str(timeout), url], timeout=timeout+1))
    except subprocess.SubprocessError as exc:
        raise OSError from exc


ROOT = Path(__file__).parent
ARCHIVE = 'https://web.archive.org/web/'


def lookup(site, year, fetch=fetch_archive):
    if not re.fullmatch(r'[0-9]{4}', year) or not 1996 <= int(year) <= datetime.now().year:
        raise ValueError
    url = site if '://' in site else 'https://' + site
    parts = urlsplit(url)
    host = parts.hostname or ''
    if (parts.scheme not in ('http', 'https') or parts.username is not None
            or not re.fullmatch(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}', host)
            or re.search(r'[\s\\]', url) or parts.port == 0):
        raise ValueError
    url = parts._replace(fragment='').geturl()
    target = year + '0701'
    result = dict(calendar=ARCHIVE + year + '*/' + quote(url, safe=':/?&=%+'))
    try:
        query = urlencode(dict(url=url, timestamp=target))
        with fetch('https://archive.org/wayback/available?' + query, timeout=9) as response:
            snap = json.load(response)['archived_snapshots'].get('closest')
        if not snap:
            return dict(result, state='missing')
        stamp = snap['timestamp']
        replay = urlsplit(snap['url'])
        if (not snap['available'] or str(snap['status']) != '200'
                or replay.netloc != 'web.archive.org'
                or not re.fullmatch('[0-9]{14}', stamp)
                or not replay.path.startswith('/web/' + stamp + '/http')):
            raise ValueError
        date = datetime.strptime(stamp, '%Y%m%d%H%M%S')
        return dict(result, state='found', date=date.strftime('%d %b %Y'),
                    link=replay._replace(scheme='https').geturl())
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return dict(result, state='offline')


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        req = urlsplit(self.path)
        if req.path == '/api':
            q = parse_qs(req.query)
            try:
                data = json.dumps(lookup(q['site'][0], q['year'][0])).encode()
            except (KeyError, ValueError):
                return self.send_error(400)
            mime = 'application/json'
        elif req.path in ('/', '/style.css', '/main.js'):
            file = req.path[1:] or 'index.html'
            data = (ROOT / file).read_bytes()
            mime = {'index.html':'text/html','style.css':'text/css','main.js':'text/javascript'}[file]
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', 8766), Handler).serve_forever()
