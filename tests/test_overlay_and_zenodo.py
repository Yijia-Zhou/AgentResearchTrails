"""Regression checks for overlay quality, TeX hygiene, and strict v1.0.0 Zenodo archive snapshots."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import package_zenodo_split  # noqa: E402


def extract_math_spans(text: str) -> list[str]:
    spans: list[str] = []
    # Strip fenced code blocks first so shell/code syntax is not treated as math.
    cleaned = re.sub(r"```[\s\S]*?```", "", text)
    pattern = re.compile(
        r"\$\$([\s\S]+?)\$\$"
        r"|\\\[([\s\S]+?)\\\]"
        r"|\\\(([\s\S]+?)\\\)"
        r"|(?<![A-Za-z0-9\\$])\$([^\s$](?:[^$\n]*?[^\s$])?)\$(?![A-Za-z0-9$])"
    )
    for match in pattern.finditer(cleaned):
        inner = next(group for group in match.groups() if group is not None)
        spans.append(inner)
    return spans


def make_synthetic_split_case(root: Path, case: str = "c356") -> Path:
    case_dir = root / case
    codex_home = case_dir / "codex-home"
    sessions_dir = codex_home / "sessions" / "2026" / "12" / "01"
    overlay_dir = case_dir / "overlay"
    sessions_dir.mkdir(parents=True, exist_ok=True)
    overlay_dir.mkdir(parents=True, exist_ok=True)

    count = package_zenodo_split.EXPECTED_SESSION_COUNTS[case]
    index_lines = []
    for i in range(count):
        sid = f"00000000-0000-4000-8000-{i:012d}"
        index_lines.append(json.dumps({"id": sid, "thread_name": f"[03-{i+1:02d}] synthetic"}))
        (sessions_dir / f"rollout-{i}.jsonl").write_text(
            json.dumps({"type": "session_meta", "payload": {"id": sid}}) + "\n",
            encoding="utf-8",
        )
    (codex_home / "session_index.jsonl").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    (overlay_dir / "annotations.json").write_text(
        json.dumps({"schemaVersion": 1, "annotations": [{"sessionId": "modified", "note": {"en": "post-v1"}}]}),
        encoding="utf-8",
    )
    (overlay_dir / "translations.json").write_text(
        json.dumps({
            "schemaVersion": 1,
            "translations": [{
                "sourceSha256": next(iter(package_zenodo_split.V1_TRANSLATION_SHA256S)),
                "text": "MODIFIED POST-V1 TEXT",
                "occurrences": [{"sessionId": "00000000-0000-4000-8000-000000000000", "eventId": "e1"}],
            }],
        }),
        encoding="utf-8",
    )
    return case_dir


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

    def test_translations_have_clean_text_and_valid_math_escapes(self) -> None:
        doc = json.loads((ROOT / "overlay/translations.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["schemaVersion"], 1)
        translations = doc["translations"]
        self.assertEqual(len(translations), 469)
        for idx, entry in enumerate(translations):
            text = entry["text"]
            self.assertNotIn("[?:", text, f"idx={idx}")
            self.assertNotIn("&#x", text, f"idx={idx}")
            for bad_delim in ("\\\\(", "\\\\)", "\\\\[", "\\\\]"):
                self.assertNotIn(bad_delim, text, f"double-escaped delimiter {bad_delim!r} in idx={idx}")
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
            for span in extract_math_spans(text):
                bad_inner = re.findall(r"\\_|\\[<>]|\\\\,", span)
                self.assertEqual(bad_inner, [], f"bad TeX escape {bad_inner} in idx={idx}: {span!r}")
            cjk = re.findall(r"[\u4e00-\u9fff]+", text)
            if cjk:
                self.assertEqual(cjk, ["连续带"], f"unexpected CJK in idx={idx}: {cjk}")

    def test_v1_frozen_overlay_snapshots_match_tag_digests(self) -> None:
        v1_dir = ROOT / "overlay/v1.0.0"
        for name, digest in package_zenodo_split.V1_OVERLAY_SHA256S.items():
            actual = hashlib.sha256((v1_dir / name).read_bytes()).hexdigest()
            self.assertEqual(actual, digest, name)

    def test_v1_filter_helpers_preserve_schema_and_scope(self) -> None:
        v1_dir = ROOT / "overlay/v1.0.0"
        ann_doc, tr_doc = package_zenodo_split.load_frozen_v1_overlay(v1_dir)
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

    def test_load_frozen_v1_overlay_rejects_missing_or_tampered_snapshots(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            missing_dir = tmp_path / "does-not-exist"
            with self.assertRaises(FileNotFoundError):
                package_zenodo_split.load_frozen_v1_overlay(missing_dir)

            # Missing translations.json
            partial_no_tr = tmp_path / "no-tr"
            partial_no_tr.mkdir()
            (partial_no_tr / "annotations.json").write_bytes((ROOT / "overlay/v1.0.0/annotations.json").read_bytes())
            with self.assertRaises(FileNotFoundError):
                package_zenodo_split.load_frozen_v1_overlay(partial_no_tr)

            # Missing annotations.json
            partial_no_ann = tmp_path / "no-ann"
            partial_no_ann.mkdir()
            (partial_no_ann / "translations.json").write_bytes((ROOT / "overlay/v1.0.0/translations.json").read_bytes())
            with self.assertRaises(FileNotFoundError):
                package_zenodo_split.load_frozen_v1_overlay(partial_no_ann)

            # Tampered translations.json
            tampered_tr = tmp_path / "tampered-tr"
            tampered_tr.mkdir()
            (tampered_tr / "annotations.json").write_bytes((ROOT / "overlay/v1.0.0/annotations.json").read_bytes())
            (tampered_tr / "translations.json").write_bytes(b'{"schemaVersion": 1, "translations": []}\n')
            with self.assertRaises(ValueError):
                package_zenodo_split.load_frozen_v1_overlay(tampered_tr)

            # Tampered annotations.json
            tampered_ann = tmp_path / "tampered-ann"
            tampered_ann.mkdir()
            (tampered_ann / "annotations.json").write_bytes(b'{"schemaVersion": 1, "annotations": []}\n')
            (tampered_ann / "translations.json").write_bytes((ROOT / "overlay/v1.0.0/translations.json").read_bytes())
            with self.assertRaises(ValueError):
                package_zenodo_split.load_frozen_v1_overlay(tampered_ann)

    def test_direct_packager_call_uses_frozen_default_and_enforces_published_digest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            split_root = tmp_path / "split"
            out_dir = tmp_path / "out"
            out_dir.mkdir()
            make_synthetic_split_case(split_root, "c356")

            # Direct call with no v1_overlay_dir must still use frozen defaults, NOT modified case overlay.
            res = package_zenodo_split.build_split_logs_package(
                split_root, "c356", out_dir, verify_published_sha256=False
            )
            with zipfile.ZipFile(res["zip_path"], "r") as zf:
                ann_data = json.loads(zf.read("agentresearchtrails-c356-logs-2026-12-06/overlay/annotations.json"))
                tr_data = json.loads(zf.read("agentresearchtrails-c356-logs-2026-12-06/overlay/translations.json"))
            self.assertEqual(ann_data, {"schemaVersion": 1, "annotations": []})
            self.assertEqual(tr_data, {"schemaVersion": 1, "translations": []})

            # Strict mode (default verify_published_sha256=True) must fail and remove temporary archive.
            strict_out = tmp_path / "strict-out"
            strict_out.mkdir()
            with self.assertRaises(ValueError):
                package_zenodo_split.build_split_logs_package(split_root, "c356", strict_out)
            self.assertEqual(list(strict_out.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
