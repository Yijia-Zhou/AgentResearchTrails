"""Build checks run with synthetic inputs, local Git and no npm downloads."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from tools import build_site as build
from tools import package_site_bundle as pack


class BuildTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name).resolve()
        self.cfg = pack.load_config()

    def test_registered_pins(self):
        self.assertEqual(len(pack.pinned_digest(self.cfg['siteTag'])), 64)
        self.assertEqual(len(pack.root_assets()), 9)
        for digest in self.cfg['viewerAssets'].values():
            self.assertRegex(digest, '^[a-f0-9]{64}$')

    def logs(self, name):
        path = self.work / 'logs.zip'
        with zipfile.ZipFile(path, 'w') as archive:
            archive.writestr('public/overlay/sessions.json', b'old')
            archive.writestr('public/codex-home/session_index.jsonl', b'index')
            archive.writestr('public/codex-home/' + name, b'rollout')
        return path, {'root': 'public', 'bytes': path.stat().st_size,
                      'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}

    def test_archive_identity_checked_before_extraction(self):
        path, source = self.logs('sessions/2026/12/01/rollout-2026-12-01T00-00-00-abc.jsonl')
        data = path.read_bytes()
        for bad, message in [(data[:-1], 'size'), (b'X' + data[1:], 'SHA-256')]:
            path.write_bytes(bad)
            with self.assertRaisesRegex(ValueError, message):
                build.unpack_logs(path, self.work, source)
            self.assertFalse((self.work / 'codex-home').exists())
        path.write_bytes(data)
        home = build.unpack_logs(path, self.work, source)
        self.assertEqual((home / 'session_index.jsonl').read_bytes(), b'index')
        self.assertEqual(next(home.glob('sessions/**/*.jsonl')).read_bytes(), b'rollout')
        self.assertFalse((self.work / 'overlay').exists())

    def test_unexpected_member_within_home(self):
        path, source = self.logs('../escape')
        with self.assertRaisesRegex(ValueError, 'Unexpected archive path'):
            build.unpack_logs(path, self.work, source)
        self.assertFalse((self.work / 'escape').exists())

    @patch.object(shutil, 'which', return_value='npm')
    def test_refuse_wrong_node_or_npm_before_install(self, which):
        exporter = self.cfg['exporter']
        for versions in [['v0'], ['v' + exporter['nodeVersion'], '0']]:
            with patch.object(subprocess, 'check_output', side_effect=versions), \
                    patch.object(subprocess, 'run') as run:
                with self.assertRaisesRegex(ValueError, 'expected'):
                    build.prepare_exporter(self.work, self.work, exporter, False)
                run.assert_not_called()

    @unittest.skipUnless(shutil.which('git'), 'Git required for snapshot test')
    def test_build_uses_commit_and_preserves_local_edits(self):
        repo = self.work / 'dirty checkout'
        repo.mkdir()
        def git(*args):
            return subprocess.check_output(['git', '-C', repo, *args], text=True).strip()

        git('init', '-q')
        for name in ('.npmrc', 'package.json', 'package-lock.json', 'server.js',
                     'public/a', 'scripts/b', 'src/c'):
            (repo / name).parent.mkdir(exist_ok=True)
            (repo / name).write_bytes(b'original')
        git('add', '.')
        # Write a local, unreferenced commit without invoking user commit hooks.
        commit = git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                     'commit-tree', git('write-tree'), '-m', 'snapshot')
        (repo / 'server.js').write_bytes(b'local changes')
        (repo / 'public/extra').write_bytes(b'extra')
        exporter = dict(self.cfg['exporter'], commit=commit)
        versions = ['v' + exporter['nodeVersion'], exporter['npmVersion']]
        calls = []
        run = subprocess.run
        def invoke(cmd, **kwargs):
            if cmd[0] == 'git':
                return run(cmd, **kwargs)
            calls.append((cmd, kwargs['cwd']))

        with patch.object(shutil, 'which', return_value='npm'), \
                patch.object(subprocess, 'check_output', side_effect=versions), \
                patch.object(subprocess, 'run', side_effect=invoke):
            result = build.prepare_exporter(repo, self.work, exporter, True)
        self.assertEqual((result / 'server.js').read_bytes(), b'original')
        self.assertFalse((result / 'public/extra').exists())
        self.assertEqual((repo / 'server.js').read_bytes(), b'local changes')
        self.assertEqual(len(calls), 2)
        self.assertIn('ci', calls[0][0])
        self.assertIn('build', calls[1][0])
        for cmd, cwd in calls:
            self.assertEqual(cwd, result)
            self.assertIn('--offline', cmd)

    @patch.object(subprocess, 'run')
    def test_case_export_uses_pinned_arguments_and_rejects_version_drift(self, run):
        entry = self.cfg['cases']['rnn']
        dest = self.work / 'dist/rnn'
        dest.mkdir(parents=True)
        (dest / 'export-report.json').write_bytes(json.dumps({'dataVersion': '0' * 64}).encode())
        with self.assertRaisesRegex(ValueError, 'expected dataVersion'):
            build.export_case(self.work, self.work / 'inputs', dest.parent, 'rnn', self.cfg)
        args = run.call_args.args[0]
        for flag, key in [('--title', 'title'), ('--description', 'description'),
                          ('--canonical-url', 'canonicalUrl'), ('--package-url', 'packageUrl'),
                          ('--package-sha256', 'packageSha256')]:
            self.assertEqual(args[args.index(flag) + 1], entry[key])
        self.assertIn('--agent-text', args)
        self.assertEqual(args[args.index('--overlay') + 1], self.work / 'inputs/rnn/overlay')


if __name__ == '__main__':
    unittest.main()
