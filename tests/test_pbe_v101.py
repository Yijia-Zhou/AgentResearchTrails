"""Synthetic, offline tests for the PBE public materials migration."""

import io
import json
import sys
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_pbe_v101 as build
from pbe_v101 import check_public as checks


class PBEMaterialsTest(unittest.TestCase):
    def test_five_parts_and_restore(self):
        with mock.patch.object(build, "SIZE", 4):
            for size in (16, 21):
                with self.assertRaises(ValueError):
                    build.split(bytes(size))
            for size in (17, 20):
                data = bytes(range(size))
                parts = build.split(data)
                self.assertEqual([n[-4:] for n in sorted(parts)], [f".00{i}" for i in range(1, 6)])
                self.assertEqual(b"".join(parts[n] for n in sorted(parts)), data)
                note = build.restore(data)
                self.assertIn(checks.sha(data).encode(), note)
                for name in build.PARTS:
                    self.assertIn(name.encode(), note)

    def test_deterministic_zip_and_pinned_inventory(self):
        files = {"example.txt": b"sample", "example2.txt": b"edited"}
        files["SHA256SUMS"] = build.sums(files)
        for method in (zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED):
            data = build.pack(files, "test/", method)
            self.assertEqual(data, build.pack(dict(reversed(list(files.items()))), "test/", method))
            self.assertEqual(files, build.unpack(data, checks.sha(data), "test/", "SHA256SUMS"))
            with self.assertRaisesRegex(ValueError, "unexpected public input"):
                build.unpack(data, build.OLD_ZIP, "test/", "SHA256SUMS")
            corrupt = build.pack(dict(files, extra=b"bad"), "test/", method)
            with self.assertRaisesRegex(ValueError, "SHA256SUMS"):
                build.unpack(corrupt, checks.sha(corrupt), "test/", "SHA256SUMS")
            self.assertIsNone(zipfile.ZipFile(io.BytesIO(data)).testzip())

    def test_strict_manifest(self):
        with self.assertRaises(ValueError):
            checks.previous(b"tampered manifest")
        for bad in ("../extra", "/absolute", "nested//name", r"dir\file", "C:/private", "./dir"):
            with self.assertRaises(ValueError):
                checks.manifest(build.sums({bad: b"example"}))
        with self.assertRaises(ValueError):
            checks.manifest(build.sums({"file": b"test"}) * 2)

    def test_external_only_and_history(self):
        refs = json.loads(build.text(build.ASSETS / "references.json"))
        self.assertEqual(4, len(refs))
        self.assertEqual({row["path"] for row in refs}, checks.EXTERNAL)
        self.assertTrue(all(row["source"].startswith("https://") for row in refs))
        source = {r["path"]: r["sha256"] for r in refs}
        source.update({n: checks.sha(n.encode()) for n in checks.SUBSTITUTED})
        source.update({f"file{i}": checks.sha(bytes(i)) for i in range(82)})
        historical = [dict(path=n, sha256=h) for n, h in source.items()]
        prior = dict(source)
        for n in checks.SUBSTITUTED:
            prior[n] = checks.sha((n + " public").encode())
        rows = checks.reconcile(historical, prior, refs)
        self.assertEqual(82, sum(r["status"] == "unchanged" for r in rows))
        self.assertEqual(7, sum(r["status"] == "v1.0.0-public" for r in rows))
        self.assertEqual(checks.EXTERNAL, {r["path"] for r in rows if r["publicSha256"] is None})
        with self.assertRaisesRegex(ValueError, "unexpected historical substitution"):
            checks.reconcile(historical, dict(prior, file0="0" * 64), refs)
        with self.assertRaisesRegex(ValueError, "reference set"):
            checks.reconcile(historical, prior, refs[:-1])
        with self.assertRaisesRegex(ValueError, "reference fingerprint"):
            checks.reconcile(historical, prior, [dict(refs[0], sha256="f" * 64), *refs[1:]])

    def test_unexpected_pdf_fails(self):
        for n, b in [("extra.PDF", b"data"), ("other.dat", b"%PDF-1.7")]:
            with self.assertRaisesRegex(ValueError, "unexpected PDFs"):
                build.migrate({**dict.fromkeys(checks.EXTERNAL, b"%PDF-"), n: b})
