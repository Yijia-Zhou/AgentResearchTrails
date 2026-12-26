"""Fixed-archive erratum tests. No customer logs, network or protected URLs."""
from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from tools import package_logs_v101 as v


class LogRepair(unittest.TestCase):
    def test_scope_and_decisions(self):
        fields = json.loads(v.pinned(v.DATA / 'changes.json', v.PLAN))
        keys = {(f['session'], f['line'], f['path']) for f in fields}
        self.assertEqual(len(keys), len(fields))
        self.assertEqual(len(keys), 147)
        review = [row for f in fields for row in f['review']]
        self.assertEqual(len(review), 201)
        self.assertEqual(len({r['group'] for r in review}), 146)
        self.assertEqual(Counter(r['group'][0] for r in review),
                         dict(A=20, W=81, G=17, H=38, E=32, F=8, L=4, M=1))
        self.assertEqual(sum('retain' in r for r in review), 45)
        edits = [e for f in fields for e in f['edits']]
        self.assertEqual(sum(len(e.get('refs', [])) for e in edits), 39)
        self.assertEqual(Counter(e['action'] for e in edits),
                         dict(recover=18, body=148, fragment=8, rg=4, khanna=2))
        for f in fields:
            for row in f['review']:
                actions = {e.get('group') for e in f['edits']}
                self.assertEqual(row['group'] in actions, 'retain' not in row)
            self.assertTrue(all(a['end'] <= b['begin'] for a, b in zip(f['edits'], f['edits'][1:])))

    def test_public_results_only(self):
        rows = [
            dict(title='First\nresult', url='https://example.invalid/', ref_id='turn2view1'),
            dict(title='Second', url='[link redacted]', ref_id='turn2view2', snippet='omit me'),
            dict(title='Error', url=None, ref_id='turn2view3'),
        ]
        raw = [v.compact({'payload': {'item': {'results': rows}}})]
        edit = dict(first=0, stop=3, sourceLine=1, refs=[r['ref_id'] for r in rows], keepStatus=True)
        text = v.result_headers(edit, raw)
        self.assertEqual(v.CITE.findall(text), edit['refs'])
        self.assertIn('First\nresult (https://example.invalid/)', text)
        self.assertIn('Second ([link redacted])', text)
        self.assertIn('[No source URL recorded.]', text)
        self.assertNotIn('omit me', text)
        with self.assertRaises(ValueError):
            v.result_headers(dict(edit, refs=edit['refs'][::-1]), raw)

    def test_t10b_mirrors_and_nested_sibling(self):
        # Two representations have distinct prefixes, lengths, paths and no common digest.
        src = [
            {'payload': {'item': {'aggregated_output': 'article and supplement'}}},
            {'payload': {'output': [{'text': 'untouched'}, {
                'text': v.compact({'output': 'Warning\narticle…', 'exit': 0})}]}},
        ]
        raw = ''.join(v.compact(x) + '\n' for x in src).encode()
        fields = [
            dict(line=1, path='/payload/item/aggregated_output',
                 edits=[dict(action='khanna', begin=0, end=22)]),
            dict(line=2, path='/payload/output/1/text/@/output',
                 edits=[dict(action='khanna', begin=8, end=16)]),
        ]
        a, b = [json.loads(x)['payload'] for x in v.revise(raw, fields, []).splitlines()]
        self.assertEqual(a['item']['aggregated_output'], v.KHANNA)
        self.assertEqual(b['output'][0], src[1]['payload']['output'][0])
        self.assertEqual(json.loads(b['output'][1]['text']), {'output': 'Warning\n' + v.KHANNA, 'exit': 0})

    def test_local_code_replay(self):
        result = v.render(dict(action='rg', ranges=[[1, 2, [1]], [4, 4, [4]]]),
                          [], ['a', 'b', 'c', 'd'])
        self.assertEqual(result, '1:a\n2-b\n--\n4:d\n')
        with self.assertRaises(ValueError):
            v.apply_ranges('x', {'edits': [dict(action='rg', begin=0, end=1,
                                               ranges=[[1, 1, [1]]])]}, [], ['y'])

    def test_unicode_and_boundaries(self):
        action = dict(action='body', begin=2, end=4)
        self.assertEqual(v.apply_ranges('前🍐中间后', dict(edits=[action]), [], []), '前🍐' + v.OMIT + '后')
        for edits in ([action, action], [dict(action, end=6)], [dict(action, begin=-1)]):
            with self.assertRaises(ValueError):
                v.apply_ranges('前🍐中间后', dict(edits=edits), [], [])

    def test_overlay_filter_preserves_occurrences(self):
        overlay = dict(cases=[{'sessionIds': ['a']}, {'sessionIds': ['b']}],
                       translations={'translations': [{'occurrences': [{'sessionId': 'a'}, {'sessionId': 'b'}]}]},
                       annotations={'annotations': []}, sessions={'sessions': []})
        got = v.slice_overlay(overlay, {'a'})
        self.assertEqual(json.loads(got['cases.json']), [{'sessionIds': ['a']}])
        self.assertEqual(json.loads(got['overlay/translations.json'])['translations'],
                         [{'occurrences': [{'sessionId': 'a'}]}])
        self.assertEqual(len(overlay['translations']['translations'][0]['occurrences']), 2)

    def test_no_write_on_wrong_input_or_existing_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'archive.zip'
            v.archive(path, {'data': b'test'})
            with self.assertRaises(FileExistsError):
                v.archive(path, {})
            with self.assertRaises(ValueError):
                v.pinned(path, v.INPUT, text=False)
            with zipfile.ZipFile(path) as z:
                self.assertEqual(z.read('archive/data'), b'test')
                self.assertEqual(z.read('archive/SHA256SUMS.txt'), f'{v.sha(b"test")}  data\n'.encode())
