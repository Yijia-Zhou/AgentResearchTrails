#!/usr/bin/env python3
"""Rebuild and verify the site bundle from the published unified session logs."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

if __package__:
    from . import package_site_bundle as bundle
else:
    import package_site_bundle as bundle


def unpack_logs(archive, work, source):
    """Only stage the session index and rollouts from the exact public archive."""
    bundle.require(archive.is_file() and archive.stat().st_size == source['bytes'],
                   'Expected the public unified session-log ZIP (wrong size or missing file)')
    data = archive.read_bytes()
    bundle.require(hashlib.sha256(data).hexdigest() == source['sha256'],
                   'Public session-log ZIP SHA-256 mismatch')
    prefix = source['root'] + '/codex-home/'
    home = work / 'codex-home'
    with zipfile.ZipFile(io.BytesIO(data)) as logs:
        for item in logs.infolist():
            if not item.filename.startswith(prefix) or item.is_dir():
                continue
            name = item.filename[len(prefix):]
            bundle.require(name == 'session_index.jsonl' or re.fullmatch(
                r'sessions/[0-9]{4}/[0-9]{2}/[0-9]{2}/rollout-[0-9T-]+[a-f0-9-]+\.jsonl', name),
                f'Unexpected archive path: {name!r}')
            dest = home / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            with logs.open(item) as src, dest.open('xb') as dst:
                shutil.copyfileobj(src, dst)
    return home


def prepare_exporter(repo, work, exporter, offline):
    """Build an isolated snapshot. Never install into or switch the caller's checkout."""
    commit = exporter['commit']
    bundle.require(re.fullmatch('[0-9a-f]{40}', commit), 'Expected a full exporter commit ID')
    npm = shutil.which('npm')
    bundle.require(npm, 'npm not found')
    for tool, expected in [('node', 'v' + exporter['nodeVersion']), (npm, exporter['npmVersion'])]:
        actual = subprocess.check_output([tool, '--version'], cwd=work, text=True).strip()
        bundle.require(actual == expected, f'{tool}: expected {expected}, found {actual}')

    path = work / 'exporter'
    snapshot = work / 'source.zip'
    subprocess.run(['git', '--no-replace-objects', '-C', repo, '-c', 'core.autocrlf=false',
                    'archive', '--format=zip', '-o', snapshot, commit, '--',
                    '.npmrc', 'package.json', 'package-lock.json', 'server.js', 'public', 'scripts', 'src'],
                   check=True)
    with zipfile.ZipFile(snapshot) as source:
        source.extractall(path)
    print(f"Building {exporter['repository']} @ {commit} with Node {exporter['nodeVersion']}"
          f" and npm {exporter['npmVersion']}", flush=True)
    flags = ['--offline'] if offline else []
    subprocess.run([npm, 'ci', '--include=dev', '--strict-allow-scripts', '--no-fund',
                    '--no-audit', '--registry=https://registry.npmjs.org/', *flags], cwd=path, check=True)
    subprocess.run([npm, *flags, 'run', 'build'], cwd=path, check=True)
    return path


def export_case(exporter, inputs, dist, case, cfg):
    common = cfg['common']
    entry = cfg['cases'][case]
    source = inputs / case
    target = dist / case
    bundle.require(common['agentText'] is True, 'The published site requires agent text')
    args = [
        'node', 'server.js', 'export-static', '--source', common['source'],
        '--codex-home', source / 'codex-home', '--repo', common['repo'],
        '--project-path-semantics', common['projectPathSemantics'], '--agent-text',
        '--overlay', source / 'overlay', '--agent-cases', source / 'cases.json',
        '--title', entry['title'], '--description', entry['description'],
        '--canonical-url', entry['canonicalUrl'], '--home-url', common['homeUrl'],
        '--home-label', common['homeLabel'], '--package-url', entry['packageUrl'],
        '--package-sha256', entry['packageSha256'], '--out', target,
    ]
    print(f'Exporting {case} ...', flush=True)
    subprocess.run(args, cwd=exporter, stdout=subprocess.DEVNULL, check=True)
    report = json.loads((target / 'export-report.json').read_bytes())
    version = report['dataVersion']
    bundle.require(version == entry['dataVersion'],
                   f"{case}: expected dataVersion {entry['dataVersion']}, got {version}")
    print(f"{case}: {report['sessionCount']} sessions, {report['fileCount']} files, {version}", flush=True)


def build(args):
    cfg = bundle.load_config()
    bundle.check_output(args.out)
    if args.check_pinned:
        bundle.pinned_digest(cfg['siteTag'])
    with tempfile.TemporaryDirectory(prefix='art-') as tmp:
        work = Path(tmp).resolve()
        home = unpack_logs(args.logs, work, cfg['sourceArchive'])
        inputs = work / 'cases'
        overlay = bundle.ROOT / 'overlay'
        subprocess.run([sys.executable, '-I', bundle.ROOT / 'tools/split_case_sites.py',
                        '--codex-home', home, '--overlay', overlay, '--cases', overlay / 'cases.json',
                        '--out', inputs], check=True)
        exporter = prepare_exporter(args.exporter.resolve(), work, cfg['exporter'], args.offline)
        dist = work / 'dist'
        dist.mkdir()
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            tasks = [pool.submit(export_case, exporter, inputs, dist, case, cfg) for case in cfg['cases']]
            for task in tasks:
                task.result()
        for name, source in bundle.root_assets().items():
            shutil.copyfile(source, dist / name)
        bundle.package(dist, args.out, cfg, check_pinned=args.check_pinned)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--logs', type=Path, required=True, help='Published unified log ZIP pinned in tools/site-export-config.json')
    parser.add_argument('--exporter', type=Path, required=True,
                        help='Local session-analyzer Git repository containing the pinned commit')
    parser.add_argument('--offline', action='store_true', help='Use only the local npm cache')
    parser.add_argument('--jobs', type=int, choices=range(1, 5), default=1,
                        help='Concurrent case exports (default: 1)')
    bundle.add_output_options(parser)
    args = parser.parse_args()
    try:
        build(args)
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        parser.exit(1, f'Build failed: {exc}\n')


if __name__ == '__main__':
    main()
