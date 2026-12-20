"""Regression checks for overlay quality and frozen v1.0.0 Zenodo archive snapshots."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import package_zenodo_split  # noqa: E402


class OverlayQualityTests(unittest.TestCase):
    def test_sessions_have_descriptive_bilingual_titles(self) -> None:
        doc = json.loads((ROOT / "overlay/sessions.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["schemaVersion"], 1)
        sessions = doc["sessions"]
        self.assertEqual(len(sessions), 77)
        for entry in sessions:
            en = entry["title"]["en"]
            self.assertTrue(en.strip())
            self.assertNotIn("Research subagent", en)
            if "zh" in entry["title"]:
                zh = entry["title"]["zh"]
                self.assertTrue(zh.strip())
                self.assertNotIn("研究子会话", zh)

    def test_annotations_have_no_dangling_draft_ids(self) -> None:
        doc = json.loads((ROOT / "overlay/annotations.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["schemaVersion"], 1)
        annotations = doc["annotations"]
        self.assertEqual(len(annotations), 34)
        for entry in annotations:
            self.assertEqual(entry["status"], "reviewed")
            for lang in ("zh", "en"):
                left = re.findall(r"\b(?:P6|N7|N8|N9|N10|R3)\b", entry["note"][lang])
                self.assertEqual(left, [], f"Draft ID {left} in {entry['eventId']} [{lang}]")

    def test_translations_have_clean_text_and_balanced_math(self) -> None:
        doc = json.loads((ROOT / "overlay/translations.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["schemaVersion"], 1)
        translations = doc["translations"]
        self.assertEqual(len(translations), 469)
        for idx, entry in enumerate(translations):
            text = entry["text"]
            self.assertNotIn("[?:", text, f"idx={idx}")
            self.assertNotIn("&#x", text, f"idx={idx}")
            self.assertNotIn("\\\\[", text, f"idx={idx}")
            self.assertNotIn("\\\\]", text, f"idx={idx}")
            self.assertEqual(
                len(re.findall(r"(?<!\\)\\\(", text)),
                len(re.findall(r"(?<!\\)\\\)", text)),
                f"unbalanced \\( \\) in idx={idx}",
            )
            self.assertEqual(
                len(re.findall(r"(?<!\\)\\\[", text)),
                len(re.findall(r"(?<!\\)\\\]", text)),
                f"unbalanced \\[ \\] in idx={idx}",
            )
            self.assertEqual(len(re.findall(r"(?<!\\)\$\$", text)) % 2, 0, f"unbalanced $$ in idx={idx}")
            cjk = re.findall(r"[\u4e00-\u9fff]+", text)
            if cjk:
                self.assertEqual(cjk, ["连续带"], f"unexpected CJK in idx={idx}: {cjk}")

    def test_v1_frozen_overlay_snapshots_match_tag_digests(self) -> None:
        v1_dir = ROOT / "overlay/v1.0.0"
        expected = {
            "annotations.json": "7719f95cfa08752c0224a60eb4816ef0f88e925a8eaa259a770662be84f932ca",
            "translations.json": "514f40cbd7d94c8cc3a3492fbe221a10b377202225028452c69c119150e64fba",
        }
        for name, digest in expected.items():
            actual = hashlib.sha256((v1_dir / name).read_bytes()).hexdigest()
            self.assertEqual(actual, digest, name)

    def test_v1_filter_helpers_preserve_schema_and_scope(self) -> None:
        v1_dir = ROOT / "overlay/v1.0.0"
        ann_doc = json.loads((v1_dir / "annotations.json").read_text(encoding="utf-8"))
        tr_doc = json.loads((v1_dir / "translations.json").read_text(encoding="utf-8"))
        sample_sid = "7b437f2f-ee1e-4620-af5c-30e531b2f4a4"
        ann_bytes = package_zenodo_split.filter_v1_annotations(ann_doc, {sample_sid})
        ann_out = json.loads(ann_bytes.decode("utf-8"))
        self.assertEqual(ann_out["schemaVersion"], 1)
        self.assertTrue(ann_out["annotations"])
        self.assertTrue(all(a["sessionId"] == sample_sid for a in ann_out["annotations"]))
        self.assertEqual(len(ann_out["annotations"]), 7)

        tr_bytes = package_zenodo_split.filter_v1_translations(tr_doc, {sample_sid})
        tr_out = json.loads(tr_bytes.decode("utf-8"))
        self.assertEqual(tr_out["schemaVersion"], 1)
        self.assertTrue(tr_out["translations"])
        for t in tr_out["translations"]:
            self.assertIn(t["sourceSha256"], package_zenodo_split.V1_TRANSLATION_SHA256S)
            self.assertTrue(all(o["sessionId"] == sample_sid for o in t["occurrences"]))


if __name__ == "__main__":
    unittest.main()
