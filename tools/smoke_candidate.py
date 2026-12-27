#!/usr/bin/env python3
"""P2-B smoke test of the four v1.0.1 log packages. No site bundle or upload.

Use build_site.py's pinned toolchain. Temporary English viewer/agent exports
omit Raw routes and use reserved .invalid package URLs. Never pin their
dataVersion. P2-C must rebuild using assigned record URLs and normal flags.
"""
from __future__ import annotations

import argparse
import base64
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

if __package__:
    from . import build_site
else:
    import build_site

bundle = build_site.bundle
require = bundle.require
EXPECTED = {'pbe': 28, 'pn4': 28, 'c356': 4, 'rnn': 17}
STAGE = re.compile(
    r'cases\.json|overlay/(?:annotations|translations|sessions)\.json|'
    r'codex-home/(?:session_index|sessions/\d{4}/\d{2}/\d{2}/rollout-[0-9Ta-f-]+)\.jsonl'
)


def read(path):
    return json.loads(path.read_bytes())


def stage(package, dest):
    """Stage only named exporter inputs, never arbitrary archive paths."""
    data = package.read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        prefix = package.stem + '/'
        for info in archive.infolist():
            if info.is_dir():
                continue
            require(info.filename.startswith(prefix), 'Unexpected package root')
            name = info.filename[len(prefix):]
            if not STAGE.fullmatch(name):
                require(not name.startswith(('codex-home/', 'overlay/')), 'Unexpected exporter input')
                continue
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(info) as src, path.open('xb') as dst:
                shutil.copyfileobj(src, dst)
    return hashlib.sha256(data).hexdigest()


def anchors(src, overlays, case):
    """Recheck translated source digests from JSONL independently of the exporter."""
    lookup = defaultdict(dict)
    for row in overlays['translations']:
        for ref in row['occurrences']:
            events = lookup[ref['sessionId']]
            require(ref['eventId'] not in events, 'Duplicate translation occurrence')
            events[ref['eventId']] = row['sourceSha256']
    for row in overlays['annotations']:
        lookup[row['sessionId']].setdefault(row['eventId'], None)
    seen = set()
    locators = {}
    for path in (src / 'codex-home/sessions').rglob('*.jsonl'):
        lines = path.read_bytes().splitlines()
        sid = json.loads(lines[0])['payload']['id']
        require(sid not in seen, 'Duplicate rollout')
        seen.add(sid)
        filename = path.relative_to(src / 'codex-home/sessions').as_posix()
        for event, digest in lookup.get(sid, {}).items():
            owner, layer, role, ref = event.split(':', 3)
            require((owner, layer) == (sid, 'logical'), 'Unexpected event owner/layer')
            if role == 'call':
                matches = [(n, p['item']) for n, line in enumerate(lines, 1) if ref.encode() in line
                           for p in [json.loads(line)['payload']] if p.get('type') == 'item_completed'
                           and p['item'].get('id') == ref]
                require(digest is None and len(matches) == 1 and matches[0][1]['type'] == 'CommandExecution',
                        'Expected one command annotation target')
                locators[event] = (filename, matches[0][0])
                continue
            require(role in ('assistant', 'user') and 1 <= int(ref) <= len(lines), 'Invalid message anchor')
            locators[event] = (filename, int(ref))
            p = json.loads(lines[int(ref) - 1])['payload']
            if p['type'] == 'item_completed':
                p = p['item']
                require(p['type'] == 'AgentMessage' and role == 'assistant', 'Wrong agent message')
            else:
                require(p['type'] == 'message' and p['role'] == role, 'Wrong message anchor')
            if digest is not None:
                text = '\n'.join(block['text'] for block in p['content'])
                require(hashlib.sha256(text.encode()).hexdigest() == digest, 'Translation source mismatch')
    require(set(lookup) <= seen and len(seen) == EXPECTED[case]
            and seen == {t['sessionId'] for t in overlays['sessions']}, f'{case}: wrong session set')
    return locators


def permalink(ref, locators):
    filename, line = locators[ref['eventId']]
    fields = [ref['sessionId'], ref['layer'], filename, line]
    encoded = base64.urlsafe_b64encode(json.dumps(fields, separators=(',', ':')).encode())
    return '#ref=sf1.' + encoded.decode().rstrip('=')


def check_rendered(out, case, entry, overlays, locators):
    report = read(out / 'export-report.json')
    data = out / 'data' / report['dataVersion']
    index = read(data / 'overlay/index.json')
    agents = read(out / 'agents/index.json')
    require(index['dataVersion'] == agents['dataVersion'] == report['dataVersion'], 'Inconsistent export')
    bundle.check_page(case, entry, (out / 'index.html').read_text('utf-8'), (out / 'llms.txt').read_text('utf-8'))
    bundle.check_sessions(case, agents, report)
    titles = read(data / index['sessionTitlesPath'])['sessions']
    rows = {'sessions': titles}
    for kind in ('annotation', 'translation'):
        rows[kind + 's'] = [row for path in index[kind + 'Paths'] for row in read(data / path)]
    for kind, expected in overlays.items():
        require(len(rows[kind]) == len(expected), f'{case}: {kind} count')
        key = {'sessions': 'sessionId', 'annotations': 'eventId', 'translations': 'sourceSha256'}[kind]
        by_key = {row[key]: row for row in rows[kind]}
        for source in expected:
            target = by_key[source[key]]
            require(all(target[k] == v for k, v in source.items() if k != 'occurrences'),
                    f'{case}: {kind} content drift')
            if kind == 'sessions':
                continue
            require(target['markdown'], 'Missing rendered overlay')
            refs = target.get('occurrences', [target])
            require([(r['sessionId'], r['eventId']) for r in refs] ==
                    [(r['sessionId'], r['eventId']) for r in source.get('occurrences', [source])]
                    and all(r['permalink'] == permalink(r, locators) for r in refs), 'Detached event')
    counts = dict(sessionTitles=len(titles), annotations=len(rows['annotations']),
                  translations=len(rows['translations']), draftWarnings=0,
                  translatedEvents=sum(len(t['occurrences']) for t in rows['translations']))
    require(report['sessionCount'] == EXPECTED[case]
            and all(report['overlay'][k] == v for k, v in counts.items()), f'{case}: bad export report')
    return counts


def export(case, work, cfg, exporter, digest):
    src = work / case
    out = work / ('smoke-' + case)
    common = cfg['common']
    entry = dict(cfg['cases'][case], packageUrl=f'https://example.invalid/{case}.zip', packageSha256=digest)
    print(f'Exporting {case} ...', flush=True)
    subprocess.run([
        'node', 'server.js', 'export-static', '--source', common['source'],
        '--codex-home', src / 'codex-home', '--repo', common['repo'],
        '--project-path-semantics', common['projectPathSemantics'], '--agent-text',
        '--overlay', src / 'overlay', '--agent-cases', src / 'cases.json',
        '--title', entry['title'], '--description', entry['description'],
        '--canonical-url', entry['canonicalUrl'], '--home-url', common['homeUrl'],
        '--home-label', common['homeLabel'], '--package-url', entry['packageUrl'],
        '--package-sha256', digest, '--out', out, '--locales', 'en', '--no-raw',
    ], cwd=exporter, stdout=subprocess.DEVNULL, check=True)
    return out, entry


def smoke(args, work):
    cfg = bundle.load_config()
    reference = bundle.ROOT / 'overlay'
    fields = ('sessions', 'annotations', 'translations')
    packages = {}
    combined = defaultdict(list)
    for case in EXPECTED:
        src = work / case
        digest = stage(args.packages / f'agentresearchtrails-{case}-logs-v1.0.1.zip', src)
        overlays = {k: read(src / 'overlay' / (k + '.json'))[k] for k in fields}
        locators = anchors(src, overlays, case)
        calls = sum(':logical:call:' in event for event in locators)
        packages[case] = (digest, overlays, calls, locators)
        for key, rows in overlays.items():
            combined[key].extend(rows)
        combined['cases'].extend(read(src / 'cases.json'))
    for key, rows in combined.items():
        doc = read(reference / (key + '.json'))
        require(Counter(json.dumps(r, sort_keys=True) for r in rows) ==
                Counter(json.dumps(r, sort_keys=True) for r in (doc if key == 'cases' else doc[key])),
                f'{key}: split packages differ from reviewed overlay')
    require([len(combined[k]) for k in fields] == [77, 34, 469]
            and sum(len(t['occurrences']) for t in combined['translations']) == 520
            and sum(v[2] for v in packages.values()) == 2, 'Unexpected v1.0.1 totals')
    exporter = build_site.prepare_exporter(args.exporter.resolve(), work, cfg['exporter'], args.offline)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {k: pool.submit(export, k, work, cfg, exporter, v[0]) for k, v in packages.items()}
        results = {}
        for case, future in futures.items():
            out, entry = future.result()
            digest, overlays, calls, locators = packages[case]
            results[case] = dict(check_rendered(out, case, entry, overlays, locators), commandAnnotations=calls,
                                 packageSha256=digest)
    print(json.dumps(dict(exporter=cfg['exporter']['commit'], locales=['en'], raw=False,
                          cases=results, result='PASS'), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--packages', type=Path, required=True, help='Directory of candidate split log ZIPs')
    parser.add_argument('--exporter', type=Path, required=True, help='Local session-analyzer Git repository')
    parser.add_argument('--offline', action='store_true', help='Use only the local npm cache')
    parser.add_argument('--jobs', type=int, choices=range(1, 5), default=1)
    with tempfile.TemporaryDirectory(prefix='art-smoke-') as temporary:
        smoke(parser.parse_args(), Path(temporary).resolve())
