"""Synthetic negative controls for the P2-B smoke script."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from tools import smoke_candidate as smoke


class SmokeTests(unittest.TestCase):
    def test_staging_rejects_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = Path(tmp) / 'case.zip'
            with zipfile.ZipFile(package, 'w') as z:
                z.writestr('case/overlay/../../surprise', b'x')
            with self.assertRaises(ValueError):
                smoke.stage(package, Path(tmp) / 'work')
            self.assertFalse((Path(tmp) / 'surprise').exists())

    @patch.dict(smoke.EXPECTED, {'example': 1})
    def test_anchors_reject_wrong_source_and_ambiguous_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)
            f = src / 'codex-home/sessions/rollout.jsonl'
            f.parent.mkdir(parents=True)
            cmd = dict(type='item_completed', item=dict(id='command1', type='CommandExecution'))
            records = [dict(id='s'), dict(type='message', role='user', content=[dict(text='abc')]), cmd]
            raw = [json.dumps(dict(payload=p)) + '\n' for p in records]
            f.write_text(''.join(raw), encoding='utf-8')
            event = 's:logical:user:2'
            call = 's:logical:call:command1'
            tr = dict(sourceSha256=hashlib.sha256(b'abc').hexdigest(),
                      occurrences=[dict(sessionId='s', eventId=event)])
            doc = dict(sessions=[dict(sessionId='s')], translations=[tr],
                       annotations=[dict(sessionId='s', eventId=call)])
            self.assertEqual(smoke.anchors(src, doc, 'example'),
                             {event: (f.name, 2), call: (f.name, 3)})
            with patch.dict(tr, sourceSha256='0' * 64), self.assertRaises(ValueError):
                smoke.anchors(src, doc, 'example')
            f.write_text(''.join(raw + [raw[-1]]), encoding='utf-8')
            with self.assertRaises(ValueError):
                smoke.anchors(src, doc, 'example')
