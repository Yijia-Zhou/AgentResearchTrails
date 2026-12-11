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


def build_split_logs_package(split_root: Path, case: str, out_dir: Path) -> dict:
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

    pkg_name = f"agentresearchtrails-{case}-logs-2026-12-06"
    zip_path = out_dir / f"{pkg_name}.zip"
    tmp_zip = out_dir / f".{pkg_name}.zip.tmp"

    files_to_pack: list[tuple[str, Path]] = []
    for path in sorted(case_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(case_dir).as_posix()
        # Exclude overlay/sessions.json (added after the frozen v1.0.0 Zenodo release for static viewer UX)
        # so reproducing the v1.0.0 session-log ZIPs preserves their published SHA-256 digests.
        if rel in (SUMS_NAME, "overlay/sessions.json"):
            continue
        files_to_pack.append((rel, path))
    files_to_pack.sort(key=lambda item: item[0])

    sums_lines: list[str] = []
    with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as zo:
        for rel, src_path in files_to_pack:
            data = src_path.read_bytes()
            sums_lines.append(f"{hashlib.sha256(data).hexdigest()}  {rel}\n")
            info = make_zip_info(f"{pkg_name}/{rel}", LOGS_DATE_TIME, zipfile.ZIP_DEFLATED)
            zo.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        sums_bytes = "".join(sorted(sums_lines, key=lambda ln: ln.split("  ", 1)[1])).encode("utf-8")
        sums_info = make_zip_info(f"{pkg_name}/{SUMS_NAME}", LOGS_DATE_TIME, zipfile.ZIP_DEFLATED)
        zo.writestr(sums_info, sums_bytes, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

    os.replace(tmp_zip, zip_path)
    sha256_hex, md5_hex, zip_bytes = digest_file(zip_path)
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
        for case in selected_cases:
            res = build_split_logs_package(split_root, case, out_dir)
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
