#!/usr/bin/env python3
"""Deterministically package AgentResearchTrails Option B per-case Zenodo archives.

Builds two kinds of per-case archival bundles (plus .sha256 sidecars) for any
subset of {pbe, pn4, c356, rnn}:
  1. --split-logs-root <dir>:
       Packages <dir>/<case>/ (preserving codex-home/ and case-relevant root
       metadata such as overlay/ and cases.json, plus a generated SHA256SUMS.txt)
       into agentresearchtrails-<case>-logs-2026-12-06.zip(.sha256).
  2. --case-materials-dir <dir> OR --case-materials-zip <zip>:
       Packages that case's top-level directory (01 PBE..., 02 PN4..., 03 C356...,
       04 RNN...) plus 公开版说明.md, a case-filtered 公开版哈希对照.csv, and
       SHA256SUMS.txt into agentresearchtrails-<case>-materials-2026-12-09.zip(.sha256),
       using ZIP_STORED for already-compressed archives so large bundles pack fast.
       For pn4 and rnn, deterministically rewrites unshared Google Docs/Drive
       links in top-level audit/summary Markdown files (8 in pn4, 1 in rnn) to
       in-package relative paths and appends a revision note to 公开版说明.md.

Cross-platform Python 3 stdlib only (works identically on Linux and Windows).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import zipfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

CASES = ("pbe", "pn4", "c356", "rnn")

EXPECTED_SESSION_COUNTS = {
    "pbe": 28,
    "pn4": 28,
    "c356": 4,
    "rnn": 17,
}

EXPECTED_REWRITTEN_LINKS = {
    "pbe": 0,
    "pn4": 8,
    "c356": 0,
    "rnn": 1,
}

CASE_MATERIAL_DIRS = {
    "pbe": "01 PBE 关联泛函",
    "pn4": "02 PN4 五维熵最小值",
    "c356": "03 C356 泛函审计",
    "rnn": "04 RNN 近混沌",
}

NOTE_NAME = "公开版说明.md"
CSV_NAME = "公开版哈希对照.csv"
SUMS_NAME = "SHA256SUMS.txt"

LOGS_DATE_TIME = (2026, 12, 6, 0, 0, 0)
MATERIALS_DATE_TIME = (2026, 12, 9, 0, 0, 0)

DEFAULT_V1_OVERLAY_DIR = Path(__file__).resolve().parent.parent / "overlay" / "v1.0.0"

V1_OVERLAY_SHA256S: dict[str, str] = {
    "annotations.json": "7719f95cfa08752c0224a60eb4816ef0f88e925a8eaa259a770662be84f932ca",
    "translations.json": "514f40cbd7d94c8cc3a3492fbe221a10b377202225028452c69c119150e64fba",
}

PUBLISHED_V1_LOGS_SHA256S: dict[str, str] = {
    "pbe": "6f5dba9aee099110f6ca8c8161e4fe802752b9b623d0aad4a53541e547d2d7e8",
    "pn4": "f34242b4105d022359475866748477e7abcb469b04464051e1b828aafd844d1f",
    "c356": "4e641396bd1647c6bc27c3352df3bfb1cf91486c2aabfb282124bb9b093cf243",
    "rnn": "e1817674d5ec500223b96ba5859c77ed782c6ac4e64d5ff4fe0e5eecf9e96269",
}

# Frozen v1.0.0 user-message translations (38 entries covering 57 occurrences).
# Filtering overlay/translations.json to this set (alongside excluding overlay/sessions.json)
# keeps v1.0.0 Zenodo session-log ZIPs byte-for-byte reproducible even after post-v1.0.0
# assistant-message translations are added to overlay/translations.json.
V1_TRANSLATION_SHA256S: frozenset[str] = frozenset({
    "ad7641e64aa3b229a04376761c4d2a3d65c5629981fcd54f769b18ff7079c774",
    "649c6c75a746b9ab4a18c8a73e0a660ad08ae2bf2bd1451dad351049a13bf84e",
    "c589aa583c8b8e78490ea136b5ab2ec8499ec8c69b3f5bdacc33d307b395c0fe",
    "83d1c683a04fee6bcea051f36ae3d0a7a5aa511b5b03b54ea20b8c80ab7985fe",
    "6e59cb9e2ca4832d44c38e5866a7732eaf35d4a4309cd55a7f64010a5cd6bb83",
    "cb96c6be0a4a4ffece0f23455a4c6ee1e5da55057e8f2a9626e6a03e698923cc",
    "2ec8fd3707d064f26662b0d23b06b8c4b2738150105536d0da1df7abc71d1621",
    "21f3d3c6b3782eec39ba019b66dafbb931f9031e5be68f173a12ab26753ef78e",
    "14ad36e80a44021f306c29be30e3336eba1361a0ee16fcb2f926bf5dc529b8ea",
    "2a3c908dfc25dedd86a6985350d209a1b7e7e409008bf257c1a5851e3d1fdf78",
    "7844bc527b24519ba9ad5830a6a70607bdfa8379c31a46f25044fa823c351026",
    "69dc11582a101e00b0e6bb9ccd91fda4e7997c58adda2c8c1235e701d73bc152",
    "e77757cbb4d49dc937f36ef696b1f15719ba358496a1c0b2aead9426090f4a6c",
    "b62af0e6c1e120ae7c2486f3cda34c0df19292c07ca9a97b96ee30e4a02eec40",
    "353d8319138282ae001d578a90b0be69ea252c4f74386cebc92e16f0e44a615c",
    "197b07e96c7ce6666d123d4d56aaff30df320cd1b962a88eacf95c1fd8788051",
    "47a9dec85165a88f73d9d6c28d209e2a66a3c2f1171c34b7e8cb6fa976b8ac64",
    "46d5475a30422ca3e40459961ef0111d9e037b338e50063e5250b4cd446df77b",
    "4af9e38db5f52ba7872b44b8f25b0c21f57c79a67ccba4245265835b489259f5",
    "7947eb81c28f50b43dd63ba707317bfc8206239b3a4e0b63dceb5bd4e11e3d1a",
    "d21100558c882225af3b686f84a60c5e6b6282caf8237db4975e707f6f292104",
    "2fb2be8209d5912020af4470aa5e3d1e067e92acde7acd6e7821a06e3f188b4e",
    "add49a89539cc148b78597f286b69042e027a1d818203a90bc4afe3cfa46a7d7",
    "fa64fee862ee911471e7b836d77b3b150713a0d2b22e62b8c278e60e46ac44fd",
    "42348c14e696be2fb504e2dcd3895be6b30fe613ed54d410ddfb1435ca6ed7db",
    "adb1e4f807cb8dc17b890b6cbf832728db0b77297e49079e2c323f6d3cce3452",
    "bba47acdce7890d7b092a8dabf73aedf3c87705d96fa7af6cccff46b0512cc56",
    "403ef5b56c493712cf59003792b1a0f848f471b50232785968f19338221bb807",
    "cff90475e078479bccc1d394fa3b0ac01e27bf6bcf9908183ea6ec4a82071fd2",
    "cd845a0b1583e5965bcb2a35aee713dac79067668d38efc464fa37b4f9f6ab28",
    "bd24e2d8d7debf1298eb27db55020230d9b7545890c5122fc1640cd3b0146f80",
    "3cd5e479913bf03ceb1bfe406ba6c6cd0b6ed29742d4b19870a0202a6a75fd2b",
    "0d424e119258ea65b0eb5657a9ab91429cc600c743374f552cae192fd02ea301",
    "4dd83ca1cf51a28223d03b72d4a2f204fe1586ec78b2fe799313cdfde8525507",
    "6f70975f37489cd7828f9ae7ee702246be8f4396ee5ba9cca8b99b5c1d0ac545",
    "04d95b0488de0787b5b7fc18444564f7b7f175108b0a154aae3afb17c575cda3",
    "024951342d02351d33e3198d37ff78aadd6f870fee2c237d164f75f8590ebb57",
    "7c9691192f1b73408bbe4c0cb6d00db94375ca9d8fce0a0d5985e7a5178f083f",
})

MARKDOWN_LINK_REWRITES: dict[str, tuple[tuple[re.Pattern[str], str], ...]] = {
    "02 PN4 五维熵最小值/独立审计/PN4_global_audit_ZH.md": (
        (
            re.compile(r"\[三项审查意见与最终证据\]\(https://docs\.google\.com/document/d/[^)]+\)"),
            "[三项审查意见与最终证据](PN4_审查跟进.md)",
        ),
    ),
    "02 PN4 五维熵最小值/独立审计/PN4_审查跟进.md": (
        (
            re.compile(r"\[历史报告\]\(https://docs\.google\.com/document/d/[^)]+\)"),
            "[历史报告](PN4_global_audit_ZH.md)",
        ),
        (
            re.compile(r"\[独立审计包\]\(https://drive\.google\.com/file/d/[^)]+\)"),
            "[独立审计包](PN4_global_independent_review.zip)",
        ),
        (
            re.compile(r"\[Lean 端到端验收包\]\(https://drive\.google\.com/file/d/[^)]+\)"),
            "[Lean 端到端验收包](../最终证明/PN4_Lean4_verified_7051735e4e8c.zip)",
        ),
        (
            re.compile(r"\[证明审阅说明\]\(https://docs\.google\.com/document/d/[^)]+\)"),
            "[证明审阅说明](../最终证明/PROOF_ZH.md)",
        ),
        (
            re.compile(r"\[整树交叉核验\]\(https://drive\.google\.com/file/d/[^)]+\)"),
            "[整树交叉核验](PN4_Lean4_tree_crosscheck.zip)",
        ),
        (
            re.compile(r"\[全局干净重放\]\(https://drive\.google\.com/file/d/[^)]+\)"),
            "[全局干净重放](PN4_global_clean_replay.json)",
        ),
        (
            re.compile(r"\[独立核 Linux 回执\]\(https://drive\.google\.com/file/d/[^)]+\)"),
            "[独立核 Linux 回执](PN4_independent_review_Linux_replay.json)",
        ),
    ),
    "04 RNN 近混沌/04_分轮结果摘要.md": (
        (
            re.compile(r"\[04-RNN-near-chaos-v2\.md\]\(https://drive\.google\.com/file/d/[^)]+\)"),
            "[04-RNN-near-chaos-v2.md](04-RNN-near-chaos-v2.md)",
        ),
    ),
}

STORED_EXTENSIONS = (
    ".zip",
    ".tar.gz",
    ".tgz",
    ".gz",
    ".bz2",
    ".xz",
    ".7z",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".pdf",
    ".npy",
    ".npz",
    ".pt",
    ".pkl",
    ".whl",
)
SPLIT_VOLUME_RE = re.compile(r"\.zip\.\d{3}$", re.IGNORECASE)


def parse_cases(raw: str) -> list[str]:
    selected: list[str] = []
    for part in raw.split(","):
        case = part.strip().lower()
        if not case:
            continue
        if case not in CASES:
            raise ValueError(f"Unsupported case {case!r}; expected one of {', '.join(CASES)}")
        if case not in selected:
            selected.append(case)
    if not selected:
        raise ValueError("No cases selected")
    return selected


def should_store_uncompressed(rel_path: str) -> bool:
    lower = rel_path.lower()
    return lower.endswith(STORED_EXTENSIONS) or bool(SPLIT_VOLUME_RE.search(lower))


def make_zip_info(arcname: str, date_time: tuple[int, int, int, int, int, int], compress_type: int) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(arcname, date_time=date_time)
    info.create_system = 3
    info.external_attr = 0o644 << 16
    info.compress_type = compress_type
    return info


def digest_file(path: Path) -> tuple[str, str, int]:
    sha = hashlib.sha256()
    md5 = hashlib.md5()
    size = 0
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            sha.update(chunk)
            md5.update(chunk)
            size += len(chunk)
    return sha.hexdigest(), md5.hexdigest(), size


def write_sha256_sidecar(zip_path: Path, sha256_hex: str) -> Path:
    sidecar = zip_path.with_name(zip_path.name + ".sha256")
    sidecar.write_text(f"{sha256_hex}  {zip_path.name}\n", encoding="utf-8", newline="\n")
    return sidecar


def filter_hash_csv(raw_csv_bytes: bytes, case_dir_name: str) -> tuple[bytes, int]:
    text = raw_csv_bytes.decode("utf-8-sig")
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        raise ValueError(f"{CSV_NAME} is empty")
    header = rows[0]
    prefix = case_dir_name + "/"
    kept = []
    for row in rows[1:]:
        if len(row) >= 5:
            locs = [part.strip() for part in row[4].split(";")]
            if any(loc.startswith(prefix) for loc in locs):
                kept.append(row)
    out_buf = io.StringIO()
    writer = csv.writer(out_buf, lineterminator="\r\n")
    writer.writerow(header)
    writer.writerows(kept)
    return ("\ufeff" + out_buf.getvalue()).encode("utf-8"), len(kept)


def filter_v1_annotations(v1_ann_doc: dict, index_ids: set[str]) -> bytes:
    kept = [
        entry for entry in v1_ann_doc.get("annotations", [])
        if entry.get("sessionId") in index_ids
    ]
    out_ann = {"schemaVersion": v1_ann_doc["schemaVersion"], "annotations": kept}
    return (json.dumps(out_ann, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def filter_v1_translations(v1_tr_doc: dict, index_ids: set[str]) -> bytes:
    kept = []
    for entry in v1_tr_doc.get("translations", []):
        if entry.get("sourceSha256") not in V1_TRANSLATION_SHA256S:
            continue
        matched_occs = [
            occ for occ in entry.get("occurrences", [])
            if occ.get("sessionId") in index_ids
        ]
        if not matched_occs:
            continue
        cloned = dict(entry)
        cloned["occurrences"] = matched_occs
        kept.append(cloned)
    out_tr = {"schemaVersion": v1_tr_doc["schemaVersion"], "translations": kept}
    return (json.dumps(out_tr, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def load_frozen_v1_overlay(v1_overlay_dir: Path | None = None) -> tuple[dict, dict]:
    target_dir = DEFAULT_V1_OVERLAY_DIR if v1_overlay_dir is None else Path(v1_overlay_dir)
    if not target_dir.is_dir():
        raise FileNotFoundError(f"Missing frozen v1.0.0 overlay directory: {target_dir}")
    docs: dict[str, dict] = {}
    for name, expected_sha in V1_OVERLAY_SHA256S.items():
        file_path = target_dir / name
        if not file_path.is_file():
            raise FileNotFoundError(f"Missing frozen v1.0.0 snapshot file: {file_path}")
        raw = file_path.read_bytes()
        actual_sha = hashlib.sha256(raw).hexdigest()
        if actual_sha != expected_sha:
            raise ValueError(
                f"Frozen v1.0.0 snapshot digest mismatch for {file_path}: "
                f"expected {expected_sha}, got {actual_sha}"
            )
        docs[name] = json.loads(raw.decode("utf-8"))
    return docs["annotations.json"], docs["translations.json"]


def build_split_logs_package(
    split_root: Path,
    case: str,
    out_dir: Path,
    v1_overlay_dir: Path | None = None,
    verify_published_sha256: bool = True,
) -> dict:
    case_dir = split_root / case
    codex_home = case_dir / "codex-home"
    index_path = codex_home / "session_index.jsonl"
    sessions_dir = codex_home / "sessions"
    if not index_path.is_file():
        raise FileNotFoundError(f"Missing {index_path}")
    if not sessions_dir.is_dir():
        raise FileNotFoundError(f"Missing {sessions_dir}")

    index_ids = {
        json.loads(line)["id"]
        for line in index_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }
    rollouts = sorted(sessions_dir.rglob("*.jsonl"))
    expected_n = EXPECTED_SESSION_COUNTS[case]
    if len(index_ids) != expected_n or len(rollouts) != expected_n:
        raise AssertionError(
            f"[{case}] expected {expected_n} sessions in index/rollouts, "
            f"got index={len(index_ids)} rollouts={len(rollouts)}"
        )

    v1_ann_doc, v1_tr_doc = load_frozen_v1_overlay(v1_overlay_dir)

    pkg_name = f"agentresearchtrails-{case}-logs-2026-12-06"
    zip_path = out_dir / f"{pkg_name}.zip"
    tmp_zip = out_dir / f".{pkg_name}.zip.tmp"

    files_to_pack: list[tuple[str, Path]] = []
    for path in sorted(case_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(case_dir).as_posix()
        # Exclude overlay/sessions.json and post-v1.0.0 overlay updates (added after the frozen
        # v1.0.0 Zenodo release for static viewer UX) so reproducing the v1.0.0 session-log
        # ZIPs preserves their published SHA-256 digests.
        if rel in (SUMS_NAME, "overlay/sessions.json"):
            continue
        files_to_pack.append((rel, path))
    files_to_pack.sort(key=lambda item: item[0])

    packed_rels = {rel for rel, _ in files_to_pack}
    for required_rel in ("overlay/annotations.json", "overlay/translations.json"):
        if required_rel not in packed_rels:
            raise FileNotFoundError(f"[{case}] missing required overlay file in {case_dir}: {required_rel}")

    sums_lines: list[str] = []
    try:
        with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as zo:
            for rel, src_path in files_to_pack:
                if rel == "overlay/annotations.json":
                    data = filter_v1_annotations(v1_ann_doc, index_ids)
                elif rel == "overlay/translations.json":
                    data = filter_v1_translations(v1_tr_doc, index_ids)
                else:
                    data = src_path.read_bytes()
                sums_lines.append(f"{hashlib.sha256(data).hexdigest()}  {rel}\n")
                info = make_zip_info(f"{pkg_name}/{rel}", LOGS_DATE_TIME, zipfile.ZIP_DEFLATED)
                zo.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
            sums_bytes = "".join(sorted(sums_lines, key=lambda ln: ln.split("  ", 1)[1])).encode("utf-8")
            sums_info = make_zip_info(f"{pkg_name}/{SUMS_NAME}", LOGS_DATE_TIME, zipfile.ZIP_DEFLATED)
            zo.writestr(sums_info, sums_bytes, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

        sha256_hex, md5_hex, zip_bytes = digest_file(tmp_zip)
        if verify_published_sha256:
            expected_zip_sha = PUBLISHED_V1_LOGS_SHA256S[case]
            if sha256_hex != expected_zip_sha:
                raise ValueError(
                    f"[{case}] generated v1.0.0 session-log ZIP digest mismatch: "
                    f"expected {expected_zip_sha}, got {sha256_hex}"
                )
        os.replace(tmp_zip, zip_path)
    except Exception:
        if tmp_zip.exists():
            tmp_zip.unlink()
        raise

    sidecar = write_sha256_sidecar(zip_path, sha256_hex)
    return {
        "kind": "logs",
        "case": case,
        "sessions": expected_n,
        "entries": len(files_to_pack) + 1,
        "zip_path": str(zip_path),
        "sha256_path": str(sidecar),
        "bytes": zip_bytes,
        "sha256": sha256_hex,
        "md5": md5_hex,
    }


def resolve_materials_dir(root: Path) -> Path:
    if (root / NOTE_NAME).is_file() and (root / CSV_NAME).is_file():
        return root
    nested = root / "case-materials-public-2026-12-09"
    if (nested / NOTE_NAME).is_file() and (nested / CSV_NAME).is_file():
        return nested
    raise FileNotFoundError(f"Could not find {NOTE_NAME} and {CSV_NAME} under {root}")


def detect_zip_prefix(zf: zipfile.ZipFile) -> str:
    names = zf.namelist()
    for candidate in ("", "case-materials-public-2026-12-09/"):
        if f"{candidate}{NOTE_NAME}" in names and f"{candidate}{CSV_NAME}" in names:
            return candidate
    for name in names:
        if name.endswith("/" + NOTE_NAME):
            pref = name[: -len(NOTE_NAME)]
            if f"{pref}{CSV_NAME}" in names:
                return pref
    raise FileNotFoundError(f"Could not locate {NOTE_NAME} and {CSV_NAME} inside source zip")


def copy_stream_to_zip(
    src_stream,
    zo: zipfile.ZipFile,
    arcname: str,
    date_time: tuple[int, int, int, int, int, int],
    file_size: int,
    compress_type: int,
) -> str:
    sha = hashlib.sha256()
    if compress_type == zipfile.ZIP_DEFLATED and file_size <= 16 * 1024 * 1024:
        data = src_stream.read()
        sha.update(data)
        info = make_zip_info(arcname, date_time, zipfile.ZIP_DEFLATED)
        zo.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        return sha.hexdigest()

    info = make_zip_info(arcname, date_time, compress_type)
    info.file_size = file_size
    force_zip64 = file_size * 1.05 > zipfile.ZIP64_LIMIT
    with zo.open(info, "w", force_zip64=force_zip64) as dst:
        while True:
            chunk = src_stream.read(4 * 1024 * 1024)
            if not chunk:
                break
            sha.update(chunk)
            dst.write(chunk)
    return sha.hexdigest()


def rewrite_case_markdown(rel_path: str, data: bytes) -> tuple[bytes, int]:
    rules = MARKDOWN_LINK_REWRITES.get(rel_path)
    if not rules:
        return data, 0
    text = data.decode("utf-8")
    total = 0
    for pattern, replacement in rules:
        text, count = pattern.subn(replacement, text)
        if count != 1:
            raise AssertionError(
                f"Expected exact match count=1 for {pattern.pattern!r} in {rel_path}, got {count}"
            )
        total += count
    if "drive.google.com" in text or "docs.google.com" in text:
        raise AssertionError(f"Remaining Google Docs/Drive URL found in {rel_path} after rewriting")
    return text.encode("utf-8"), total


def update_public_note_for_case(case: str, note_bytes: bytes) -> bytes:
    if case == "pn4":
        body = (
            "## 5. 2026-12-10 Zenodo 单案例分包链接修订",
            "",
            "相对 2026-12-09 发布的 GitHub Release `v1.0.0` 统一公开总包，本单案例材料包将 "
            "`02 PN4 五维熵最小值/独立审计/PN4_global_audit_ZH.md` 中的 1 处与 `PN4_审查跟进.md` 中的 7 处"
            "未公开共享的 Google Docs/Drive 链接，统一替换为指向包内对应归档文件的相对路径；包内全部压缩包及对应 "
            "SHA-256 均保持未变。",
        )
    elif case == "rnn":
        body = (
            "## 5. 2026-12-10 Zenodo 单案例分包链接修订",
            "",
            "相对 2026-12-09 发布的 GitHub Release `v1.0.0` 统一公开总包，本单案例材料包将 "
            "`04 RNN 近混沌/04_分轮结果摘要.md` 中 1 处未公开共享的 Google Drive 链接，替换为指向同目录已有任务书的包内相对路径 "
            "`04-RNN-near-chaos-v2.md`；包内全部压缩包及对应 SHA-256 均保持未变。",
        )
    else:
        return note_bytes

    text = note_bytes.decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    section = nl.join(body)
    updated = text.rstrip() + nl + nl + section + nl
    return updated.encode("utf-8")


def build_case_materials_from_dir(mat_dir: Path, case: str, out_dir: Path) -> dict:
    case_folder_name = CASE_MATERIAL_DIRS[case]
    case_dir = mat_dir / case_folder_name
    if not case_dir.is_dir():
        raise FileNotFoundError(f"Missing case materials folder: {case_dir}")

    note_bytes = update_public_note_for_case(case, (mat_dir / NOTE_NAME).read_bytes())
    csv_bytes, csv_rows = filter_hash_csv((mat_dir / CSV_NAME).read_bytes(), case_folder_name)

    pkg_name = f"agentresearchtrails-{case}-materials-2026-12-09"
    zip_path = out_dir / f"{pkg_name}.zip"
    tmp_zip = out_dir / f".{pkg_name}.zip.tmp"

    case_files = sorted(
        (p.relative_to(mat_dir).as_posix(), p)
        for p in case_dir.rglob("*")
        if p.is_file()
    )
    if not case_files:
        raise AssertionError(f"No files found in {case_dir}")

    sums_lines: list[str] = []
    stored_count = 0
    rewritten_links = 0
    with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as zo:
        for rel, src_path in case_files:
            if rel in MARKDOWN_LINK_REWRITES:
                new_bytes, n_rewritten = rewrite_case_markdown(rel, src_path.read_bytes())
                rewritten_links += n_rewritten
                fhash = hashlib.sha256(new_bytes).hexdigest()
                info = make_zip_info(f"{pkg_name}/{rel}", MATERIALS_DATE_TIME, zipfile.ZIP_DEFLATED)
                zo.writestr(info, new_bytes, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
            else:
                ctype = zipfile.ZIP_STORED if should_store_uncompressed(rel) else zipfile.ZIP_DEFLATED
                if ctype == zipfile.ZIP_STORED:
                    stored_count += 1
                with src_path.open("rb") as src_fh:
                    fhash = copy_stream_to_zip(
                        src_fh, zo, f"{pkg_name}/{rel}", MATERIALS_DATE_TIME, src_path.stat().st_size, ctype
                    )
            sums_lines.append(f"{fhash}  {rel}\n")

        if rewritten_links != EXPECTED_REWRITTEN_LINKS[case]:
            raise AssertionError(
                f"[{case}] expected {EXPECTED_REWRITTEN_LINKS[case]} rewritten links, got {rewritten_links}"
            )

        for rel, payload in ((CSV_NAME, csv_bytes), (NOTE_NAME, note_bytes)):
            sums_lines.append(f"{hashlib.sha256(payload).hexdigest()}  {rel}\n")
            info = make_zip_info(f"{pkg_name}/{rel}", MATERIALS_DATE_TIME, zipfile.ZIP_DEFLATED)
            zo.writestr(info, payload, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

        sums_bytes = "".join(sorted(sums_lines, key=lambda ln: ln.split("  ", 1)[1])).encode("utf-8")
        sums_info = make_zip_info(f"{pkg_name}/{SUMS_NAME}", MATERIALS_DATE_TIME, zipfile.ZIP_DEFLATED)
        zo.writestr(sums_info, sums_bytes, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

    os.replace(tmp_zip, zip_path)
    sha256_hex, md5_hex, zip_bytes = digest_file(zip_path)
    sidecar = write_sha256_sidecar(zip_path, sha256_hex)
    return {
        "kind": "materials",
        "case": case,
        "case_files": len(case_files),
        "stored_files": stored_count,
        "rewritten_links": rewritten_links,
        "csv_rows": csv_rows,
        "entries": len(case_files) + 3,
        "zip_path": str(zip_path),
        "sha256_path": str(sidecar),
        "bytes": zip_bytes,
        "sha256": sha256_hex,
        "md5": md5_hex,
    }


def build_case_materials_from_zip(zf: zipfile.ZipFile, prefix: str, case: str, out_dir: Path) -> dict:
    case_folder_name = CASE_MATERIAL_DIRS[case]
    case_prefix = prefix + case_folder_name + "/"

    note_bytes = update_public_note_for_case(case, zf.read(prefix + NOTE_NAME))
    csv_bytes, csv_rows = filter_hash_csv(zf.read(prefix + CSV_NAME), case_folder_name)

    case_infos = sorted(
        (info.filename[len(prefix) :], info)
        for info in zf.infolist()
        if not info.is_dir() and info.filename.startswith(case_prefix)
    )
    if not case_infos:
        raise AssertionError(f"No members found in source zip under {case_prefix!r}")

    pkg_name = f"agentresearchtrails-{case}-materials-2026-12-09"
    zip_path = out_dir / f"{pkg_name}.zip"
    tmp_zip = out_dir / f".{pkg_name}.zip.tmp"

    sums_lines: list[str] = []
    stored_count = 0
    rewritten_links = 0
    with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as zo:
        for rel, in_info in case_infos:
            if rel in MARKDOWN_LINK_REWRITES:
                new_bytes, n_rewritten = rewrite_case_markdown(rel, zf.read(in_info))
                rewritten_links += n_rewritten
                fhash = hashlib.sha256(new_bytes).hexdigest()
                info = make_zip_info(f"{pkg_name}/{rel}", MATERIALS_DATE_TIME, zipfile.ZIP_DEFLATED)
                zo.writestr(info, new_bytes, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
            else:
                ctype = zipfile.ZIP_STORED if should_store_uncompressed(rel) else zipfile.ZIP_DEFLATED
                if ctype == zipfile.ZIP_STORED:
                    stored_count += 1
                with zf.open(in_info, "r") as src_fh:
                    fhash = copy_stream_to_zip(
                        src_fh, zo, f"{pkg_name}/{rel}", MATERIALS_DATE_TIME, in_info.file_size, ctype
                    )
            sums_lines.append(f"{fhash}  {rel}\n")

        if rewritten_links != EXPECTED_REWRITTEN_LINKS[case]:
            raise AssertionError(
                f"[{case}] expected {EXPECTED_REWRITTEN_LINKS[case]} rewritten links, got {rewritten_links}"
            )

        for rel, payload in ((CSV_NAME, csv_bytes), (NOTE_NAME, note_bytes)):
            sums_lines.append(f"{hashlib.sha256(payload).hexdigest()}  {rel}\n")
            info = make_zip_info(f"{pkg_name}/{rel}", MATERIALS_DATE_TIME, zipfile.ZIP_DEFLATED)
            zo.writestr(info, payload, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

        sums_bytes = "".join(sorted(sums_lines, key=lambda ln: ln.split("  ", 1)[1])).encode("utf-8")
        sums_info = make_zip_info(f"{pkg_name}/{SUMS_NAME}", MATERIALS_DATE_TIME, zipfile.ZIP_DEFLATED)
        zo.writestr(sums_info, sums_bytes, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

    os.replace(tmp_zip, zip_path)
    sha256_hex, md5_hex, zip_bytes = digest_file(zip_path)
    sidecar = write_sha256_sidecar(zip_path, sha256_hex)
    return {
        "kind": "materials",
        "case": case,
        "case_files": len(case_infos),
        "stored_files": stored_count,
        "rewritten_links": rewritten_links,
        "csv_rows": csv_rows,
        "entries": len(case_infos) + 3,
        "zip_path": str(zip_path),
        "sha256_path": str(sidecar),
        "bytes": zip_bytes,
        "sha256": sha256_hex,
        "md5": md5_hex,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build deterministic per-case Zenodo archives for AgentResearchTrails Option B."
    )
    parser.add_argument(
        "--split-logs-root",
        type=Path,
        help="Root directory produced by split_case_sites.py (contains pbe/, pn4/, c356/, rnn/).",
    )
    mat_group = parser.add_mutually_exclusive_group()
    mat_group.add_argument(
        "--case-materials-dir",
        type=Path,
        help="Extracted case-materials-public-2026-12-09 directory.",
    )
    mat_group.add_argument(
        "--case-materials-zip",
        type=Path,
        help="Path to case-materials-public-2026-12-09.zip.",
    )
    parser.add_argument(
        "--out",
        required=True,
        type=Path,
        help="Output staging directory for per-case .zip and .sha256 files.",
    )
    parser.add_argument(
        "--cases",
        default=",".join(CASES),
        help="Comma-separated case subset to build (default: pbe,pn4,c356,rnn).",
    )
    parser.add_argument(
        "--v1-overlay",
        type=Path,
        default=None,
        help="Path to frozen v1.0.0 overlay directory (defaults to <repo>/overlay/v1.0.0; required and SHA-256 checked).",
    )
    parser.add_argument(
        "--no-verify-v1-sha256",
        action="store_true",
        help="Skip verifying generated session-log ZIPs against published v1.0.0 SHA-256 digests (for synthetic/non-v1 testing).",
    )
    parser.add_argument(
        "--manifest-out",
        type=Path,
        help="Optional path to write a JSON summary of generated archives and digests.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.split_logs_root and not args.case_materials_dir and not args.case_materials_zip:
        raise SystemExit("Error: provide at least one of --split-logs-root, --case-materials-dir, or --case-materials-zip.")

    selected_cases = parse_cases(args.cases)
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []

    if args.split_logs_root:
        split_root = args.split_logs_root.resolve()
        v1_overlay_dir = args.v1_overlay.resolve() if args.v1_overlay is not None else DEFAULT_V1_OVERLAY_DIR
        for case in selected_cases:
            res = build_split_logs_package(
                split_root,
                case,
                out_dir,
                v1_overlay_dir=v1_overlay_dir,
                verify_published_sha256=not args.no_verify_v1_sha256,
            )
            results.append(res)
            print(
                f"[logs:{case}] {Path(res['zip_path']).name} | "
                f"{res['bytes']:,} bytes | sha256={res['sha256']} | md5={res['md5']}"
            )

    if args.case_materials_dir:
        mat_dir = resolve_materials_dir(args.case_materials_dir.resolve())
        for case in selected_cases:
            res = build_case_materials_from_dir(mat_dir, case, out_dir)
            results.append(res)
            print(
                f"[materials:{case}] {Path(res['zip_path']).name} | "
                f"{res['bytes']:,} bytes | sha256={res['sha256']} | md5={res['md5']} | "
                f"stored={res['stored_files']}/{res['case_files']} csv_rows={res['csv_rows']} "
                f"rewritten_links={res['rewritten_links']}"
            )

    if args.case_materials_zip:
        with zipfile.ZipFile(args.case_materials_zip.resolve(), "r") as zf:
            prefix = detect_zip_prefix(zf)
            for case in selected_cases:
                res = build_case_materials_from_zip(zf, prefix, case, out_dir)
                results.append(res)
                print(
                    f"[materials:{case}] {Path(res['zip_path']).name} | "
                    f"{res['bytes']:,} bytes | sha256={res['sha256']} | md5={res['md5']} | "
                    f"stored={res['stored_files']}/{res['case_files']} csv_rows={res['csv_rows']} "
                    f"rewritten_links={res['rewritten_links']}"
                )

    if args.manifest_out:
        manifest_path = args.manifest_out.resolve()
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return 0


if __name__ == "__main__":
    sys.exit(main())
