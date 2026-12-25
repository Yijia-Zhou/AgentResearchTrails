"""Verify the reviewed release before extraction, or smoke-test the deployed site."""
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import zipfile

CASES = ('pbe', 'pn4', 'c356', 'rnn')
ROOT = Path('dist')
ROOT_FILES = (
    'index.html', '404.html', 'favicon.ico', 'favicon.svg', 'llms.txt',
    'robots.txt', 'sitemap.xml', '_headers', 'viewer-notices.txt',
)
MAX_FILE_BYTES = 25 * 1024**2
MAX_TOTAL_BYTES = 4 * 1024**3


def extract(path, digest):
    with path.open('rb') as stream:
        actual = hashlib.file_digest(stream, 'sha256').hexdigest()
    if actual != digest:
        raise ValueError('ZIP differs from the reviewed SHA-256')
    if Path(str(path) + '.sha256').read_text().split() != [digest, path.name]:
        raise ValueError('Unexpected release checksum file')
    with zipfile.ZipFile(path) as archive:
        names = set()
        total = 0
        for item in archive.infolist():
            name = item.filename
            parts = name.split('/')
            total += item.file_size
            if (parts[0] != 'dist' or len(parts) < 2 or '\\' in name
                    or any(x in ('', '.', '..') for x in parts)
                    or name in names or stat.S_ISLNK(item.external_attr >> 16)
                    or item.file_size > MAX_FILE_BYTES or total > MAX_TOTAL_BYTES):
                raise ValueError(f'Invalid asset or size: {name!r}')
            names.add(name)
        required = {'dist/' + f for f in ROOT_FILES}
        for case in CASES:
            required.update(f'dist/{case}/{f}' for f in (
                'index.html', 'static-config.json', 'llms.txt', 'agents/index.json', 'export-report.json'))
        if required - names:
            raise ValueError(f'Missing assets: {sorted(required - names)}')
        for case in CASES:
            config = json.loads(archive.read(f'dist/{case}/static-config.json'))
            if not config['capabilities']['overlay'] or not re.fullmatch('[a-f0-9]{64}', config['dataVersion']):
                raise ValueError(f'Invalid configuration for {case}')
        ROOT.mkdir()  # Only extract into a fresh directory on a clean runner.
        archive.extractall()
        print(f'Checked {len(names)} files, {total} bytes, SHA-256 {actual}')


def mismatch(url, expected, actual, response):
    offset = next((i for i, (a, b) in enumerate(zip(expected, actual)) if a != b),
                  min(len(expected), len(actual)))
    headers = getattr(response, 'headers', {})
    fields = ('CF-Ray', 'CF-Cache-Status', 'Content-Type', 'Content-Encoding', 'CF-Mitigated')
    metadata = ' '.join(f'{k}={ascii(headers.get(k, "-"))[:100]}' for k in fields)
    markers = [m.decode() for m in (b'/cdn-cgi/', b'cloudflareinsights.com', b'cf-chl-')
               if m in actual and m not in expected]
    return (f'Live bytes differ at {url} HTTP={getattr(response, "status", None)} '
            f'expected={len(expected)}:{hashlib.sha256(expected).hexdigest()} '
            f'actual={len(actual)}:{hashlib.sha256(actual).hexdigest()} '
            f'first_offset={offset} {metadata} added_markers={markers}')


NOT_FOUND_PROBE = '__verify_not_found_404__'


def _request(url):
    return Request(url, headers={
        'User-Agent': 'AgentResearchTrails-DeployCheck/1.0 (+https://github.com/Yijia-Zhou/AgentResearchTrails)',
    })


def check_live():
    files = ['index.html', 'favicon.ico', 'llms.txt', 'robots.txt', 'sitemap.xml']
    for case in CASES:
        files.extend([case + '/index.html', case + '/static-config.json'])
    for host in ('agentresearchtrails.org', 'www.agentresearchtrails.org'):
        for name in files:
            url = 'https://' + host + '/' + name.removesuffix('index.html')
            try:
                response = urlopen(_request(url), timeout=15)
            except HTTPError as error:
                ray = error.headers.get('CF-Ray', 'unavailable')
                raise OSError(f'{url} returned HTTP {error.code} (CF-Ray {ray})') from error
            with response:
                status = getattr(response, 'status', None)
                if status != 200:
                    ray = getattr(response, 'headers', {}).get('CF-Ray', 'unavailable')
                    raise ValueError(f'{url} returned HTTP {status}, expected 200 (CF-Ray {ray})')
                expected = (ROOT / name).read_bytes()
                actual = response.read()
                if actual != expected:
                    raise ValueError(mismatch(url, expected, actual, response))
        not_found_url = f'https://{host}/{NOT_FOUND_PROBE}'
        try:
            response = urlopen(_request(not_found_url), timeout=15)
        except HTTPError as error:
            if error.code != 404:
                ray = error.headers.get('CF-Ray', 'unavailable')
                raise OSError(f'{not_found_url} returned HTTP {error.code} (CF-Ray {ray}), expected 404') from error
            with error:
                expected = (ROOT / '404.html').read_bytes()
                actual = error.read()
                if actual != expected:
                    raise ValueError(mismatch(not_found_url, expected, actual, error))
        else:
            with response:
                status = getattr(response, 'status', 200)
                raise ValueError(f'{not_found_url} returned HTTP {status}, expected 404')
        print(f'{host}: {len(files)} live files + HTTP 404 page matched')


if __name__ == '__main__':
    if sys.argv[1:] == ['--live']:
        for attempt in range(6):
            try:
                check_live()
                break
            except (OSError, ValueError) as error:
                if attempt == 5:
                    raise
                print(error)
                time.sleep(10)
    else:
        extract(Path(sys.argv[1]), sys.argv[2])
