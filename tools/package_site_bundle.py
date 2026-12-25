#!/usr/bin/env python3
"""Validate a four-case export and write the deterministic website ZIP and checksum."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
import platform
import re
import stat
import subprocess
import sys
import tempfile
import zipfile
import zlib

if __package__:
    from . import verify_site_bundle as verifier
else:
    import verify_site_bundle as verifier

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / 'tools/site-export-config.json'
WORKFLOW = ROOT / '.github/workflows/deploy-cloudflare.yml'
DEFAULT_OUT = Path('build/release')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load_config():
    cfg = json.loads(CONFIG.read_bytes())
    require(set(cfg['cases']) == set(verifier.CASES), 'Unexpected case set')
    settings = cfg['packaging']
    # A new ZIP layout needs a corresponding writer and verifier.
    require(settings['formatVersion'] == 1 and settings['archiveName'] == 'AgentResearchTrails-dist.zip'
            and settings['rootPrefix'] == 'dist/' and settings['compression'] == 'deflate'
            and settings['pathOrder'] == 'lexicographic' and settings['includeDirectoryEntries'] is False
            and settings['createSystem'] == 3 and settings['fileMode'] == '100644'
            and 0 <= settings['compressionLevel'] <= 9, 'Unsupported site ZIP settings')
    stamp = datetime.strptime(settings['timestamp'], '%Y-%m-%dT%H:%M:%S')
    require(1980 <= stamp.year <= 2107 and stamp.second % 2 == 0, 'Unrepresentable ZIP timestamp')
    return cfg


def pinned_digest(tag):
    """The reviewed deployment workflow is the only source of the expected ZIP hash."""
    text = WORKFLOW.read_text(encoding='utf-8')
    tags = re.findall(r'^  SITE_TAG:(.*)$', text, re.M)
    hashes = re.findall(r'^  SITE_SHA256:(.*)$', text, re.M)
    require(tags == [' ' + tag] and len(hashes) == 1 and re.fullmatch(' [0-9a-f]{64}', hashes[0]),
            'Missing or conflicting deployment pins')
    return hashes[0].strip()


def inventory(root):
    """Only enumerate regular, portable files. Never follow links or Windows junctions."""
    files = {}
    seen = set()
    total = 0

    def visit(path):
        nonlocal total
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f'Link or reparse point: {path}')
        if path != root:
            name = path.relative_to(root).as_posix()
            require(re.fullmatch(r'[A-Za-z0-9_-][A-Za-z0-9_.-]*', path.name)
                    and not path.name.endswith('.') and name.casefold() not in seen,
                    f'Unsafe or colliding path: {name!r}')
            seen.add(name.casefold())
        if stat.S_ISDIR(info.st_mode):
            for child in path.iterdir():
                visit(child)
        else:
            require(path != root and stat.S_ISREG(info.st_mode), f'Expected regular site file: {path}')
            total += info.st_size
            require(info.st_size <= verifier.MAX_FILE_BYTES and total <= verifier.MAX_TOTAL_BYTES,
                    f'Site size limit exceeded at {path}')
            files[name] = path

    visit(root)
    return files


def root_assets():
    files = inventory(ROOT / 'site-root')
    require(files.keys() == set(verifier.ROOT_FILES), 'Unexpected site-root inventory')
    return files


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = {}
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'title':
            self.in_title = True
            self.values.setdefault('title', []).append('')
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.values.setdefault('canonical', []).append(attrs.get('href'))
        if tag == 'meta':
            key = attrs.get('property') or attrs.get('name')
            self.values.setdefault(key, []).append(attrs.get('content'))

    def handle_data(self, data):
        if self.in_title:
            self.values['title'][-1] += data

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False


def check_page(case, entry, page, guide):
    meta = Metadata()
    meta.feed(page)
    meta.close()
    expected = {
        'title': entry['title'],
        'canonical': entry['canonicalUrl'], 'og:url': entry['canonicalUrl'],
        'description': entry['description'], 'og:description': entry['description'],
        'twitter:description': entry['description'], 'og:title': entry['title'],
        'twitter:title': entry['title'], 'twitter:card': 'summary',
    }
    for key, value in expected.items():
        require(value and meta.values.get(key) == [value], f'{case}: invalid {key} metadata')
    package = guide.partition('## Source package\n')[2].partition('\n## ')[0].strip()
    require(package == f"- [Download the source package](<{entry['packageUrl']}>)\n"
                       f"- SHA-256: {entry['packageSha256']}",
            f'{case}: source package mismatch')


def check_sessions(case, index, report):
    sessions = {s['sessionId']: s for s in index['sessions']}
    require(0 < len(sessions) == len(index['sessions']) == report['sessionCount'],
            f'{case}: session count mismatch')
    events = Counter()
    first = {}
    for block in index['blocks']:
        sid = block['sessionId']
        first.setdefault(sid, block['path'])
        events[sid] += block['eventCount']
    require(first.keys() == sessions.keys() and all(
        first[sid] == s['firstBlock'] and events[sid] == s['eventCount']
        for sid, s in sessions.items()), f'{case}: inconsistent agent blocks')


def plan_assets(dist, cfg):
    """Bind each permitted archive name to the reviewed or indexed content digest."""
    files = inventory(dist)
    expected = {}

    def register(name, digest, size=None):
        require(name not in expected, f'Duplicate asset: {name}')
        require(name in files, f'Missing asset: {name}')
        if size is not None:
            require(files[name].stat().st_size == size, f'Wrong asset size: {name}')
        expected[name] = digest

    def read(name):
        require(name in files, f'Missing asset: {name}')
        data = files[name].read_bytes()
        register(name, hashlib.sha256(data).hexdigest())
        return data

    for name, path in root_assets().items():
        register(name, hashlib.sha256(path.read_bytes()).hexdigest())

    for case, entry in cfg['cases'].items():
        prefix = case + '/'
        version = entry['dataVersion']
        require(re.fullmatch('[a-f0-9]{64}', version), f'{case}: invalid dataVersion')
        data = prefix + 'data/' + version + '/'
        config = json.loads(read(prefix + 'static-config.json'))
        report = json.loads(read(prefix + 'export-report.json'))
        index = json.loads(read(prefix + 'agents/index.json'))
        manifest = json.loads(read(data + 'manifest.json'))
        require(all(doc['dataVersion'] == version for doc in (config, report, index, manifest)),
                f'{case}: mismatched dataVersion')
        common = cfg['common']
        require(config['title'] == config['siteLabel'] == entry['title']
                and config['home'] == {'url': common['homeUrl'], 'label': common['homeLabel']}
                and config['overlay'] == 'overlay/index.json'
                and config['sessionTitles'] == 'overlay/sessions.json'
                and all(config['capabilities'][key] is True for key in ('raw', 'agentText', 'overlay')),
                f'{case}: unexpected static configuration')
        check_page(case, entry, read(prefix + 'index.html').decode(), read(prefix + 'llms.txt').decode())
        for name, digest in cfg['viewerAssets'].items():
            register(prefix + name, digest)
        for item in manifest['files']:
            require(item['path'].endswith('.json'), f'{case}: unexpected data file')
            register(data + item['path'], item['sha256'], item['bytes'])
        for required in ('catalog.json', config['overlay'], config['sessionTitles']):
            require(data + required in expected, f'{case}: incomplete manifest, missing {required}')
        for block in index['blocks']:
            require(re.fullmatch(r'agents/sessions/[0-9a-f]{24}/[0-9]+\.md', block['path']),
                    f'{case}: invalid agent block path')
            register(prefix + block['path'], block['sha256'], block['bytes'])
        check_sessions(case, index, report)
        case_files = [files[n] for n in expected if n.startswith(prefix)]
        require(len(case_files) == report['fileCount']
                and sum(p.stat().st_size for p in case_files) == report['totalBytes'],
                f'{case}: export report totals differ')
    extra = files.keys() - expected.keys()
    if extra:
        raise ValueError(f'Unregistered site file: {min(extra)}')
    return files, expected


def write_archive(target, settings, files, expected):
    stamp = datetime.fromisoformat(settings['timestamp']).timetuple()[:6]
    with zipfile.ZipFile(target, 'x') as archive:
        for name, path in sorted(files.items()):
            payload = path.read_bytes()
            require(hashlib.sha256(payload).hexdigest() == expected[name], f'Content mismatch: {name}')
            info = zipfile.ZipInfo(settings['rootPrefix'] + name, stamp)
            info.create_system = settings['createSystem']
            info.external_attr = int(settings['fileMode'], 8) << 16
            archive.writestr(info, payload, compress_type=zipfile.ZIP_DEFLATED,
                             compresslevel=settings['compressionLevel'])


def check_output(out):
    require(not out.is_symlink() and not out.exists(), f'Choose a new output directory: {out}')


def package(dist, out, cfg, *, check_pinned=False):
    check_output(out)
    require(not out.resolve().is_relative_to(dist.resolve()), 'Output must be outside dist')
    pin = pinned_digest(cfg['siteTag']) if check_pinned else None
    files, expected = plan_assets(dist, cfg)
    print(f"{cfg['siteTag']} | Python {platform.python_version()} | zlib {zlib.ZLIB_RUNTIME_VERSION}",
          flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    # Stage beside the destination so the ZIP and sidecar appear together on success.
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        work = Path(tmp).resolve()
        ready = work / 'release'
        ready.mkdir()
        archive = ready / cfg['packaging']['archiveName']
        write_archive(archive, cfg['packaging'], files, expected)
        with archive.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        if pin is not None:
            require(pin == digest, f'Pinned SHA-256 mismatch. Expected {pin}, rebuilt {digest}')
        archive.with_suffix('.zip.sha256').write_bytes(f'{digest}  {archive.name}\n'.encode('ascii'))
        # Exercise the unmodified deployment entry point in an empty working directory.
        # Reading every member to EOF during extraction also verifies its ZIP CRC.
        subprocess.run([sys.executable, '-I', verifier.__file__, archive, digest], cwd=work, check=True)
        extracted = inventory(work / 'dist')
        require(extracted.keys() == files.keys(), 'Extracted file list differs')
        for name, path in files.items():
            require(path.read_bytes() == extracted[name].read_bytes(), f'Round-trip mismatch: {name}')
        size = archive.stat().st_size
        check_output(out)
        ready.rename(out)
    status = 'PIN MATCH' if check_pinned else 'CANDIDATE (deployment pin not checked)'
    print(f'{status} | {len(files)} files | ZIP {size} bytes | {out / archive.name}\nSHA-256 {digest}')
    return digest


def add_output_options(parser):
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT,
                        help='New output directory for the ZIP and checksum (default: build/release)')
    parser.add_argument('--check-pinned', action='store_true',
                        help='Require the deployment workflow tag and SHA-256 before saving')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dist', type=Path, default=Path('dist'), help='Completed static site tree')
    add_output_options(parser)
    args = parser.parse_args()
    try:
        package(args.dist, args.out, load_config(), check_pinned=args.check_pinned)
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        parser.exit(1, f'Packaging failed: {exc}\n')


if __name__ == '__main__':
    main()
