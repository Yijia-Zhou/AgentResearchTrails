#!/usr/bin/env python3
"""Offline, fixed-input erratum for the v1.0.0 public log archive only."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import zipfile

DATA = Path(__file__).resolve().parent / 'logs_v101'
ROOT = 'research-session-logs-public-2026-12-06/'
INPUT = 'aba7987963acdeec88b6aaaee407637ac09aab75607b792e3ab41bba6435b5a6'
SOURCE = '55874114eca28843d9d4797208de5fa3747cf4bdc0da40d2d5b587b057598de1'
PLAN = '73a76d97c5b23977ad43476596a6ef518f31e9513502376e5ef91fa22c35ebb5'
FREEZE = '9891fe57f5a3567a3cda6a83027b395694df1a57'
OVERLAY = {
    'translations': 'cc567e0ada79fae0259ca16e0582274b69baad02daf5a64a781ba4f88483d399',
    'cases': 'c570a57f8af4aca6dc1af10db730348cbb3068d76d1d0b8240aae45501bfc881',
    'sessions': '31d5d8ffec9fe8589570ec693d427d3b4a5ae472574ef041f0b2404fc5f9c25e',
    'annotations': 'e0475c90c0882c6e77f96269d1c00d1ca0ea1e0d0b7942dd7e91150cb1a94158',
}
CASES = {'01': 'pbe', '02': 'pn4', '03': 'c356', '04': 'rnn'}
CITE = re.compile(r'\ue200cite\ue202(turn\d+[a-zA-Z_]+\d+)\ue201')
DIVIDER = '-' * 80 + '\n'
OMIT = ' [Third-party body omitted in v1.0.1.]'
KHANNA = ('[PDF excerpts omitted in v1.0.1. Khanna et al., article p. 5 and '
          'supplement pp. 2, 3, 4, 8, 21, 22, 23. See the PBE source inventory.]')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pinned(path, expected, *, text=True):
    data = path.read_bytes()
    if text:
        data = data.replace(b'\r\n', b'\n')
    require(sha(data) == expected, f'Unexpected bytes for {path.name}')
    return data


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def document(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode()


def result_headers(edit, records):
    results = json.loads(records[edit['sourceLine'] - 1])['payload']['item']['results']
    selected = results[edit['first']:edit['stop']]
    require([r['ref_id'] for r in selected] == edit['refs'], 'Source order mismatch')
    out = '' if edit['keepStatus'] else OMIT
    for row in selected:
        title, url = row.get('title') or '', row.get('url') or ''
        require(not url or url.startswith(('https://', 'http://', '[link ')), 'Unknown URL form')
        # No private lookup, URL expansion, guessed title or copied result snippet.
        heading = title + (f' ({url})' if url else '')
        ref = '\ue200cite\ue202' + row['ref_id'] + '\ue201'
        out += '\n' + DIVIDER + heading + '\n' + ref + (OMIT if url else ' [No source URL recorded.]')
    return out + '\n'


def render(edit, records, source):
    kind = edit['action']
    if kind == 'body':
        return OMIT
    if kind == 'fragment':
        return '[Filtered third-party fragment omitted in v1.0.1. Exact extent of source unknown.]'
    if kind == 'khanna':
        return KHANNA
    if kind == 'recover':
        return result_headers(edit, records)
    if kind == 'rg':
        # Reconstruct only the original line-numbered matches and context using public code.
        return '--\n'.join(''.join(
            str(i) + (':' if i in hits else '-') + source[i - 1] + '\n'
            for i in range(lo, hi + 1)) for lo, hi, hits in edit['ranges'])
    raise ValueError('Unsupported edit')


def apply_ranges(value, field, records, source):
    require(isinstance(value, str), 'Expected text')
    out, cursor = [], 0
    for edit in field['edits']:
        a, b = edit['begin'], edit['end']
        require(cursor <= a < b <= len(value), 'Invalid or overlapping interval')
        change = render(edit, records, source)
        if edit['action'] == 'rg':
            require(change[:300] == value[:300], 'Unexpected local source')
        out.extend([value[cursor:a], change])
        cursor = b
    return ''.join(out) + value[cursor:]


def walk(value, path, update):
    """@ decodes one complete nested JSON string. Partial tool strings stay opaque."""
    if not path:
        return update(value)
    head, *tail = path
    if head == '@':
        obj = json.loads(value)
        require(compact(obj) == value, 'Unreviewed JSON serialization')
        return compact(walk(obj, tail, update))
    key = int(head) if isinstance(value, list) else head
    value[key] = walk(value[key], tail, update)
    return value


def revise(raw, fields, source):
    records = raw.splitlines(keepends=True)
    for field in fields:
        pos = field['line'] - 1
        row = json.loads(records[pos])
        require(compact(row).encode() + b'\n' == records[pos], 'Unexpected line encoding')
        path = field['path'].split('/')[1:]
        require(path[:2] in (['payload', 'item'], ['payload', 'output']), 'Unexpected scope')
        row = walk(row, path, lambda text: apply_ranges(text, field, records, source))
        records[pos] = compact(row).encode() + b'\n'
    return b''.join(records)


def slice_overlay(overlay, ids):
    out = {'cases.json': document([c for c in overlay['cases'] if set(c['sessionIds']) <= ids])}
    for key in ('annotations', 'sessions', 'translations'):
        obj = overlay[key]
        rows = []
        for item in obj[key]:
            if key == 'translations':
                refs = [r for r in item['occurrences'] if r['sessionId'] in ids]
                if refs:
                    rows.append(dict(item, occurrences=refs))
            elif item['sessionId'] in ids:
                rows.append(item)
        out[f'overlay/{key}.json'] = document({**obj, key: rows})
    return out


def notices(keys):
    text = """# AgentResearchTrails v1.0.1

Publisher materials and overlays © Yijia Zhou, https://github.com/Yijia-Zhou/AgentResearchTrails
under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
Third-party works retain their own terms. Logs include tool-extracted excerpts, formatting
changes and redactions. No endorsement is implied. See each retained source link in the
log and its locator in sanitize_report.json. The following credits cover reviewed groups.
"""
    files = {}
    if '01' in keys:
        text += """
* Ryan Pederson, DFT_exconditions, Apache 2.0. Local rg excerpts with line numbers
  and separators reconstructed from the unmodified source. See Apache-2.0.txt and
  https://github.com/pedersor/DFT_exconditions/blob/b2fdb79d3c6ca593f75c78dbace0af2eb42b3774/dft_exconditions/local_condition_checks.py
"""
        files['Apache-2.0.txt'] = pinned(DATA.parent / 'pbe_v101' / 'DFT-LICENSE',
            'c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4')
    if '02' in keys:
        text += """
* OQP. J.-P. Bruneton and contributors, Open Problems in Quantum Mechanics for AI Agents,
  https://openquantumproblems.com/ (CC BY 4.0). Includes tool-rendered pages 8–9 of
  complete-mub-entropy-ququart.pdf. See jpbruneton/open_quantum_problems, 9c62ab0.
"""
    if '03' in keys:
        text += """
* Achuth Chandrasekhar and Amir Barati Farimani, Agent-Guided Discovery of
  Exchange-Correlation Functionals with Physics-based Validation,
  https://arxiv.org/abs/2611.13329v1 (CC BY 4.0).
* GSCDB documentation © 2025 Jiashu Liang and Martin Head-Gordon (CC BY 4.0),
  https://github.com/JiashuLiang/GSCDB/tree/0624edaad9a694735a13cd5493e2bb63a27e0fd7
* Google Cloud documentation excerpts from https://cloud.google.com/compute/docs/
  and https://docs.cloud.google.com/docs/compute-area/gpus (CC BY 4.0).
  Credit to Google. Source page links are retained with the individual excerpts.
"""
    if '04' in keys:
        text += """
* David G. Clark, rnn-lyapunov README excerpts (MIT). See Clark-MIT.txt and
  https://github.com/davidclark1/rnn-lyapunov/tree/7ab6e1a8c51d93944fef583ce87f0f40560fcb77
"""
        files['Clark-MIT.txt'] = pinned(DATA / 'Clark-MIT.txt',
            '211b541e6fb8beed608e23f87b201fdb8befd15726d940cc5e353831916878d1')
    files['ATTRIBUTION.md'] = text.encode()
    return files


def archive(path, files):
    sums = ''.join(f'{sha(files[n])}  {n}\n' for n in sorted(files))
    items = dict(files, **{'SHA256SUMS.txt': sums.encode()})
    with zipfile.ZipFile(path, 'x') as out:
        for name in sorted(items):
            info = zipfile.ZipInfo(f'{path.stem}/{name}', (2026, 12, 26, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            out.writestr(info, items[name], zipfile.ZIP_DEFLATED, compresslevel=6)
    line = f'{sha(path.read_bytes())}  {path.name}\n'
    with path.with_suffix('.zip.sha256').open('xb') as f:
        f.write(line.encode())
    print(line, end='', flush=True)


def package(z, overlay, plan, logs, keys, out):
    sessions = [s for s in json.loads(z.read(ROOT + 'INDEX.json'))['sessions'] if s['key'][:2] in keys]
    ids = {s['id'] for s in sessions}
    files = slice_overlay(overlay, ids)
    files.update(notices(keys))
    files['INDEX.json'] = document(dict(project='/research-session-logs', sessions=sessions))
    name = 'codex-home/session_index.jsonl'
    files[name] = b''.join(line for line in z.read(ROOT + name).splitlines(keepends=True)
                           if json.loads(line)['id'] in ids)
    for s in sessions:
        files[s['path']] = logs[s['key']]
    if '02' in keys:
        name = 'context/02-PN4-full-Lean.md'
        files[name] = z.read(ROOT + name)
    review = [f for f in plan if f['session'][:2] in keys]
    files['sanitize_report.json'] = document({
        'version': '1.0.1', 'basePublicSha256': INPUT, 'overlayCommit': FREEZE,
        'scope': 'Changes to v1.0.0 only. One-based lines, zero-based indices. @ decodes JSON. '
                 'Half-open Unicode code point offsets in the public v1.0.0 leaf.',
        'fields': review,
    })
    files['README_ZH.md'] = f"""# AgentResearchTrails v1.0.1 过程日志

本包包含 {len(sessions)} 个会话、{sum(s['exportedRecords'] for s in sessions)} 条记录。
在 Session Analyzer 中使用 Codex 数据源，目录为 ./codex-home，项目为 /research-session-logs。
会话清单见 INDEX.json。cases.json 和 overlay/ 是阅读辅助层，不属于原始对话。
在解压后的包根目录运行 sha256sum -c SHA256SUMS.txt 可核对其余成员。

以公开 v1.0.0 为底本，沿用原有隐私遮盖和记录顺序。修订只涉及指定工具输出及事件副本。
丢失的检索条目仅从同一日志的公开结果补回元数据，受限链接保留占位。原工具自身的截断仍然有效。
长段参考资料按来源复核后保留或省略，无法确定来源的片段标为不确定。许可与修改说明见 ATTRIBUTION.md。

sanitize_report.json 只记录本次修订及复核。review 中 retain 给出保留依据，其他组对应 edits 的省略操作。
行号从 1 开始，数组下标从 0 开始，@ 表示解码一层 JSON，区间为旧版公开叶文本的 Unicode 码位左闭右开区间。
recover 从 sourceLine 的公开 results[first:stop] 恢复引用。rg 还原误标的本地检索行。khanna 分别处理同次调用的两份不同输出。
历史复核见 https://github.com/Yijia-Zhou/AgentResearchTrails/blob/main/docs/sanitization-audit-v1.0.0.md 。
""".encode()
    stem = 'research-session-logs-public' if len(keys) > 1 else 'agentresearchtrails-' + CASES[keys[0]] + '-logs'
    archive(out / f'{stem}-v1.0.1.zip', files)


def build(args):
    from io import BytesIO
    source = pinned(args.pb_source, SOURCE).decode().splitlines()
    overlay = {k: json.loads(pinned(args.overlay / (k + '.json'), digest))
               for k, digest in OVERLAY.items()}
    plan = json.loads(pinned(DATA / 'changes.json', PLAN))
    fields = defaultdict(list)
    for f in plan:
        fields[f['session']].append(f)
    with zipfile.ZipFile(BytesIO(pinned(args.input, INPUT, text=False))) as z:
        logs = {}
        for s in json.loads(z.read(ROOT + 'INDEX.json'))['sessions']:
            k = s['key']
            logs[k] = revise(z.read(ROOT + s['path']), fields.pop(k, []), source)
        require(len(logs) == 77 and not fields, 'Incomplete session map')
        args.out.mkdir(parents=True, exist_ok=True)
        for key in CASES:
            package(z, overlay, plan, logs, [key], args.out)
        package(z, overlay, plan, logs, list(CASES), args.out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--pb-source', type=Path, required=True)
    parser.add_argument('--overlay', type=Path, default=DATA.parents[1] / 'overlay')
    parser.add_argument('--out', type=Path, required=True)
    build(parser.parse_args())
