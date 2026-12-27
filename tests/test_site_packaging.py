"""Small four-case exports exercise the real ZIP writer and deployment verifier."""
from __future__ import annotations

import hashlib
import html
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from tools import package_site_bundle as pack


def sha(data):
    return hashlib.sha256(data).hexdigest()


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else json.dumps(data).encode())


def fixture(dist, cfg):
    viewer = b'// test'
    cfg['viewerAssets'] = {'assets/app.js': sha(viewer)}
    for name in pack.verifier.ROOT_FILES:
        put(dist / name, (pack.ROOT / 'site-root' / name).read_bytes())
    for case, entry in cfg['cases'].items():
        root = dist / case
        title = entry['title']
        version = entry['dataVersion']
        data = root / 'data' / version
        common = cfg['common']
        put(root / 'assets/app.js', viewer)
        put(root / 'static-config.json', {
            'title': title, 'siteLabel': title, 'dataVersion': version,
            'home': {'url': common['homeUrl'], 'label': common['homeLabel']},
            'capabilities': {'overlay': True, 'raw': True, 'agentText': True},
            'overlay': 'overlay/index.json', 'sessionTitles': 'overlay/sessions.json',
        })
        url = entry['canonicalUrl']
        desc = entry['description']
        page = f'<title>{html.escape(title)}</title><link rel="canonical" href="{url}">'
        for key, value in [('og:title', title), ('twitter:title', title), ('og:url', url),
                           ('description', desc), ('og:description', desc),
                           ('twitter:description', desc), ('twitter:card', 'summary')]:
            page += f'<meta name="{key}" content="{html.escape(value)}">'
        put(root / 'index.html', page.encode())
        guide = (f"## Source package\n\n- [Download the source package](<{entry['packageUrl']}>)\n"
                 f"- SHA-256: {entry['packageSha256']}\n\n## Case entries\n")
        put(root / 'llms.txt', guide.encode())
        records = []
        for name in ['catalog.json', 'overlay/index.json', 'overlay/sessions.json']:
            put(data / name, b'{}')
            records.append({'path': name, 'bytes': 2, 'sha256': sha(b'{}')})
        put(data / 'manifest.json', {'dataVersion': version, 'files': records})
        block = 'agents/sessions/' + 'a' * 24 + '/00001.md'
        put(root / block, b'event')
        put(root / 'agents/index.json', {
            'dataVersion': version,
            'sessions': [{'sessionId': case, 'firstBlock': block, 'eventCount': 1}],
            'blocks': [{'sessionId': case, 'path': block, 'eventCount': 1, 'bytes': 5, 'sha256': sha(b'event')}],
        })
        files = [p for p in root.rglob('*') if p.is_file()]
        size = sum(p.stat().st_size for p in files)
        report = {'dataVersion': version, 'sessionCount': 1, 'fileCount': len(files) + 1, 'totalBytes': 0}
        # The byte total includes the serialized report itself.
        while report['totalBytes'] != size + len(json.dumps(report)):
            report['totalBytes'] = size + len(json.dumps(report))
        put(root / 'export-report.json', report)


class PackagingTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.dist = self.root / 'dist'
        self.out = self.root / 'release'
        self.cfg = pack.load_config()
        self.archive = self.out / self.cfg['packaging']['archiveName']
        fixture(self.dist, self.cfg)

    def workflow(self, digest, tag=None):
        path = self.root / 'deploy.yml'
        put(path, f"  SITE_TAG: {tag or self.cfg['siteTag']}\n  SITE_SHA256: {digest}\n".encode())
        return patch.object(pack, 'WORKFLOW', path)

    def test_repack_independent_of_path_order_permissions_and_time(self):
        with self.workflow('0' * 64):
            digest = pack.package(self.dist, self.out, self.cfg)
        self.assertEqual(sha(self.archive.read_bytes()), digest)
        self.assertEqual(self.archive.with_suffix('.zip.sha256').read_bytes(),
                         f'{digest}  {self.archive.name}\n'.encode())
        other = self.root / 'another tree'
        for name, path in reversed(sorted(pack.inventory(self.dist).items())):
            put(other / name, path.read_bytes())
            os.utime(other / name, (1000000000, 1000000000))
            (other / name).chmod(0o755)
        with self.workflow(digest):
            pack.package(other, self.root / 'second', self.cfg, check_pinned=True)
        self.assertEqual(self.archive.read_bytes(), (self.root / 'second' / self.archive.name).read_bytes())
        with zipfile.ZipFile(self.archive) as archive:
            self.assertEqual(archive.namelist(), sorted('dist/' + p for p in pack.inventory(other)))
            expected_stamp = pack.datetime.fromisoformat(self.cfg['packaging']['timestamp']).timetuple()[:6]
            for item in archive.infolist():
                self.assertEqual(item.date_time, expected_stamp)
                self.assertEqual(item.compress_type, zipfile.ZIP_DEFLATED)
                self.assertEqual((item.create_system, item.external_attr >> 16), (3, 0o100644))

    def reject(self, error, **options):
        with self.assertRaisesRegex(ValueError, error):
            pack.package(self.dist, self.out, self.cfg, **options)
        self.assertFalse(self.out.exists())

    def test_bad_deployment_pins_leave_no_output(self):
        with self.workflow('0' * 64, 'old'):
            self.reject('deployment pins', check_pinned=True)
        with self.workflow('0' * 64):
            self.reject('Pinned SHA-256 mismatch', check_pinned=True)
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ['deploy.yml', 'dist'])

    def test_verifier_failure_discards_staged_pair(self):
        with patch.object(subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'verify')):
            with self.assertRaises(subprocess.CalledProcessError):
                pack.package(self.dist, self.out, self.cfg)
        self.assertEqual(list(self.root.iterdir()), [self.dist])

    def test_refuse_existing_or_nested_output(self):
        put(self.out / 'keep', b'old')
        with self.assertRaisesRegex(ValueError, 'new output'):
            pack.package(self.dist, self.out, self.cfg)
        self.assertEqual((self.out / 'keep').read_bytes(), b'old')
        self.out = self.dist / 'release'
        self.reject('outside dist')

    def test_unexpected_missing_and_oversized_files(self):
        extra = self.dist / 'pn4/private.txt'
        put(extra, b'no')
        self.reject('Unregistered')
        extra.unlink()
        with patch.object(pack.verifier, 'MAX_FILE_BYTES', 1):
            self.reject('size limit')
        with patch.object(pack.verifier, 'MAX_TOTAL_BYTES', 1):
            self.reject('size limit')
        (self.dist / '404.html').unlink()
        self.reject('Missing asset')

    def test_symlinks(self):
        try:
            (self.dist / 'link').symlink_to(self.root, target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        self.reject('Link or reparse')

    def test_same_length_corruption(self):
        for name in ['_headers', 'pbe/assets/app.js', 'pn4/data/*/catalog.json', 'rnn/agents/sessions/*/*.md']:
            with self.subTest(name=name):
                path = next(self.dist.glob(name))
                original = path.read_bytes()
                put(path, b'!' * len(original))
                self.reject('Content mismatch')
                put(path, original)

    def test_invalid_or_inconsistent_export(self):
        case = self.dist / 'c356'
        for name, old, new, error in [
            ('static-config.json', b'../', b'./.', 'static configuration'),
            ('agents/index.json', b'00001.md', b'00002.md', 'inconsistent agent'),
            ('agents/index.json', b'"path": "agents/sessions', b'"path": "../bad/sessions', 'agent block path'),
            ('export-report.json', b'"fileCount": ', b'"fileCount": 1', 'totals differ'),
            ('data/*/manifest.json', self.cfg['cases']['c356']['dataVersion'].encode(), b'b' * 64, 'dataVersion'),
            ('data/*/manifest.json', b'overlay/index.json', b'catalog.json', 'Duplicate asset'),
            ('index.html', b'<title>', b'<title>bad', 'invalid title'),
            ('index.html', b'canonical', b'broken', 'invalid canonical'),
            ('llms.txt', b'zenodo.org', b'bad.server', 'source package'),
        ]:
            with self.subTest(name=name, error=error):
                path = next(case.glob(name))
                before = path.read_bytes()
                put(path, before.replace(old, new, 1))
                try:
                    self.reject(error)
                finally:
                    put(path, before)


if __name__ == '__main__':
    unittest.main()
