#!/usr/bin/env python3
"""Split public codex-home logs, overlay annotations/translations, and cases.json into 4 independent case subsets."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

HEX64_RE = re.compile(r"^[a-f0-9]{64}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

CASE_PREFIXES = {
    "[01-": "pbe",
    "[02-": "pn4",
    "[03-": "c356",
    "[04-": "rnn",
}

EXPECTED_COUNTS = {
    "pbe": 28,
    "pn4": 28,
    "c356": 4,
    "rnn": 17,
}

CASE_TITLE_PREFIXES = {
    "pbe": "PBE",
    "pn4": "PN4",
    "c356": "C356",
    "rnn": "RNN",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Split AgentResearchTrails inputs into 4 case subsets.")
    parser.add_argument("--codex-home", required=True, type=Path, help="Path to source codex-home directory")
    parser.add_argument("--overlay", required=True, type=Path, help="Path to finalized overlay directory")
    parser.add_argument("--cases", required=True, type=Path, help="Path to cases.json")
    parser.add_argument("--out", required=True, type=Path, help="Output root directory for pbe/pn4/c356/rnn")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    codex_home = args.codex_home.resolve()
    overlay_dir = args.overlay.resolve()
    cases_path = args.cases.resolve()
    out_root = args.out.resolve()

    index_path = codex_home / "session_index.jsonl"
    sessions_dir = codex_home / "sessions"
    assert index_path.is_file(), f"Missing {index_path}"
    assert sessions_dir.is_dir(), f"Missing {sessions_dir}"

    # 1. Read session_index.jsonl preserving raw lines
    raw_index_lines = index_path.read_bytes().splitlines(keepends=True)
    case_index_lines: dict[str, list[bytes]] = {c: [] for c in EXPECTED_COUNTS}
    session_to_case: dict[str, str] = {}

    for raw_line in raw_index_lines:
        stripped = raw_line.strip()
        if not stripped:
            continue
        record = json.loads(stripped.decode("utf-8"))
        sid = record["id"]
        tname = record["thread_name"]
        matched_case = None
        for prefix, cname in CASE_PREFIXES.items():
            if tname.startswith(prefix):
                matched_case = cname
                break
        assert matched_case is not None, f"Unrecognized thread_name prefix: {tname!r} ({sid})"
        assert sid not in session_to_case, f"Duplicate session id in session_index.jsonl: {sid}"
        session_to_case[sid] = matched_case
        case_index_lines[matched_case].append(raw_line)

    assert len(session_to_case) == 77, f"Expected 77 sessions in index, got {len(session_to_case)}"
    for cname, expected_n in EXPECTED_COUNTS.items():
        actual_n = len(case_index_lines[cname])
        assert actual_n == expected_n, f"Case {cname}: expected {expected_n} sessions, got {actual_n}"

    # 2. Index rollout session files & verify session_meta + parent lineage
    rollout_files = sorted(sessions_dir.rglob("*.jsonl"))
    assert len(rollout_files) == 77, f"Expected 77 rollout files under {sessions_dir}, got {len(rollout_files)}"

    case_rollouts: dict[str, list[Path]] = {c: [] for c in EXPECTED_COUNTS}
    seen_sids: set[str] = set()
    parent_links: list[tuple[str, str]] = []

    for rfile in rollout_files:
        with rfile.open("r", encoding="utf-8") as fh:
            first_line = fh.readline()
        meta = json.loads(first_line)
        assert meta.get("type") == "session_meta", f"Line 1 of {rfile} is not session_meta"
        payload = meta["payload"]
        sid = payload["id"]
        assert sid in session_to_case, f"Rollout {rfile} session id {sid} missing from session_index.jsonl"
        assert sid not in seen_sids, f"Duplicate rollout file for session {sid}"
        seen_sids.add(sid)

        cname = session_to_case[sid]
        case_rollouts[cname].append(rfile)

        src = payload.get("source")
        if isinstance(src, dict) and "subagent" in src:
            spawn = src["subagent"].get("thread_spawn") or {}
            parent_id = spawn.get("parent_thread_id")
            if parent_id:
                parent_links.append((sid, parent_id))

    assert seen_sids == set(session_to_case.keys()), "Rollout session IDs do not match session_index.jsonl"
    for child_sid, parent_sid in parent_links:
        assert parent_sid in session_to_case, f"Missing parent {parent_sid} for {child_sid}"
        assert session_to_case[child_sid] == session_to_case[parent_sid], (
            f"Parent/child mismatch: {child_sid} ({session_to_case[child_sid]}) vs {parent_sid} ({session_to_case[parent_sid]})"
        )

    # 3. Load overlays and cases.json
    ann_doc = json.loads((overlay_dir / "annotations.json").read_text(encoding="utf-8"))
    tr_doc = json.loads((overlay_dir / "translations.json").read_text(encoding="utf-8"))
    sessions_overlay_path = overlay_dir / "sessions.json"
    sessions_doc = (
        json.loads(sessions_overlay_path.read_text(encoding="utf-8"))
        if sessions_overlay_path.is_file()
        else None
    )
    cases_doc = json.loads(cases_path.read_text(encoding="utf-8"))

    # Map cases.json entries
    case_groups: dict[str, list[dict]] = {c: [] for c in EXPECTED_COUNTS}
    for group in cases_doc:
        title = group["title"]
        matched = None
        for cname, tprefix in CASE_TITLE_PREFIXES.items():
            if title.startswith(tprefix):
                matched = cname
                break
        assert matched is not None, f"Unrecognized case group title: {title!r}"
        for sid in group["sessionIds"]:
            assert session_to_case.get(sid) == matched, f"cases.json session {sid} does not belong to {matched}"
        case_groups[matched].append(group)

    for cname in EXPECTED_COUNTS:
        assert len(case_groups[cname]) == 1, f"Expected 1 group for {cname} in cases.json, got {len(case_groups[cname])}"

    # Split annotations
    case_annotations: dict[str, list[dict]] = {c: [] for c in EXPECTED_COUNTS}
    for entry in ann_doc["annotations"]:
        sid = entry["sessionId"]
        cname = session_to_case.get(sid)
        assert cname is not None, f"Annotation sessionId {sid} not found in session_index"
        assert entry["status"] == "reviewed", f"Annotation still draft/non-reviewed: {entry['eventId']} ({entry['status']})"
        assert "draft:" not in entry["author"], f"Annotation author still has draft prefix: {entry['author']}"
        case_annotations[cname].append(entry)

    # Validate and split translations (handle multi-case occurrences cleanly per spec)
    assert tr_doc.get("schemaVersion") == 1, f"Unexpected translations.json schemaVersion: {tr_doc.get('schemaVersion')!r}"
    raw_translations = tr_doc.get("translations")
    assert isinstance(raw_translations, list) and len(raw_translations) >= 38, (
        f"overlay/translations.json 'translations' must be a list with >= 38 entries, got {type(raw_translations).__name__}"
    )
    case_translations: dict[str, list[dict]] = {c: [] for c in EXPECTED_COUNTS}
    seen_tr_shas: set[str] = set()
    seen_tr_occs: set[tuple[str, str]] = set()
    expected_total_occ = 0
    total_occ_out = 0
    for idx, entry in enumerate(raw_translations):
        assert isinstance(entry, dict), f"translations[{idx}] must be an object"
        sha = entry.get("sourceSha256")
        assert isinstance(sha, str) and HEX64_RE.match(sha), f"translations[{idx}].sourceSha256 invalid: {sha!r}"
        assert sha not in seen_tr_shas, f"Duplicate sourceSha256 in translations.json: {sha}"
        seen_tr_shas.add(sha)
        assert isinstance(entry.get("text"), str) and entry["text"].strip(), f"Empty translations[{idx}].text ({sha})"
        for req_key in ("sourceLanguage", "targetLanguage"):
            assert isinstance(entry.get(req_key), str) and entry[req_key].strip(), (
                f"Invalid translations[{idx}].{req_key} ({sha})"
            )
        prov = entry.get("provenance")
        assert prov in ("machine", "human"), f"Invalid translations[{idx}].provenance: {prov!r}"
        if prov == "machine":
            assert isinstance(entry.get("model"), str) and entry["model"].strip(), (
                f"Missing translations[{idx}].model for machine translation ({sha})"
            )
        tr_date = entry.get("date")
        assert isinstance(tr_date, str) and DATE_RE.match(tr_date), f"Invalid translations[{idx}].date: {tr_date!r}"
        occs = entry.get("occurrences")
        assert isinstance(occs, list) and occs, f"Empty/invalid translations[{idx}].occurrences ({sha})"
        by_case_occ: dict[str, list[dict]] = {c: [] for c in EXPECTED_COUNTS}
        for occ in occs:
            assert isinstance(occ, dict), f"Invalid occurrence in translations[{idx}]"
            sid = occ.get("sessionId")
            eid = occ.get("eventId")
            assert isinstance(sid, str) and sid.strip() and isinstance(eid, str) and eid.strip(), (
                f"Invalid occurrence identity in translations[{idx}]: {occ!r}"
            )
            occ_key = (sid, eid)
            assert occ_key not in seen_tr_occs, f"Duplicate translation occurrence {(sid, eid)}"
            seen_tr_occs.add(occ_key)
            expected_total_occ += 1
            cname = session_to_case.get(sid)
            assert cname is not None, f"Translation occurrence sessionId {sid} not found in session_index"
            by_case_occ[cname].append(occ)
        for cname, matched_occs in by_case_occ.items():
            if not matched_occs:
                continue
            cloned = dict(entry)
            cloned["occurrences"] = matched_occs
            case_translations[cname].append(cloned)
            total_occ_out += len(matched_occs)

    # Split optional session titles
    case_session_titles: dict[str, list[dict]] = {c: [] for c in EXPECTED_COUNTS}
    if sessions_doc is not None:
        assert sessions_doc.get("schemaVersion") == 1, f"Unexpected sessions.json schemaVersion: {sessions_doc.get('schemaVersion')!r}"
        raw_sessions = sessions_doc.get("sessions")
        assert isinstance(raw_sessions, list), "overlay/sessions.json 'sessions' must be a list"
        seen_title_sids: set[str] = set()
        for entry in raw_sessions:
            assert isinstance(entry, dict), f"overlay/sessions.json entry must be an object: {entry!r}"
            sid = entry.get("sessionId")
            assert isinstance(sid, str) and sid.strip(), f"Invalid sessionId in overlay/sessions.json: {sid!r}"
            title_obj = entry.get("title")
            assert isinstance(title_obj, dict), f"overlay/sessions.json title for {sid} must be an object"
            en_title = title_obj.get("en")
            assert isinstance(en_title, str) and en_title.strip(), f"Missing/empty title.en for {sid} in overlay/sessions.json"
            if "zh" in title_obj:
                zh_title = title_obj["zh"]
                assert isinstance(zh_title, str) and zh_title.strip(), f"Empty/invalid title.zh for {sid} in overlay/sessions.json"
            assert sid not in seen_title_sids, f"Duplicate sessionId in overlay/sessions.json: {sid}"
            seen_title_sids.add(sid)
            cname = session_to_case.get(sid)
            assert cname is not None, f"sessions.json sessionId {sid} not found in session_index"
            case_session_titles[cname].append(entry)
        assert len(seen_title_sids) == 77, f"Expected 77 session title entries, got {len(seen_title_sids)}"
        for cname, expected_n in EXPECTED_COUNTS.items():
            actual_n = len(case_session_titles[cname])
            assert actual_n == expected_n, f"Case {cname}: expected {expected_n} session titles, got {actual_n}"

    assert sum(len(v) for v in case_annotations.values()) == 34, "Total annotations mismatch (expected 34)"
    assert total_occ_out == expected_total_occ and expected_total_occ >= 57, (
        f"Total occurrences mismatch (expected {expected_total_occ}, got {total_occ_out})"
    )

    # 4. Write clean output tree per case and verify file hashes
    for cname in EXPECTED_COUNTS:
        c_dir = out_root / cname
        if c_dir.exists():
            shutil.rmtree(c_dir)
        c_codex = c_dir / "codex-home"
        c_overlay = c_dir / "overlay"
        c_codex.mkdir(parents=True, exist_ok=True)
        c_overlay.mkdir(parents=True, exist_ok=True)

        # session_index.jsonl (exact original lines)
        (c_codex / "session_index.jsonl").write_bytes(b"".join(case_index_lines[cname]))

        # Byte-for-byte session jsonl copy + hash verification
        for src_file in case_rollouts[cname]:
            rel = src_file.relative_to(codex_home)
            dst_file = c_codex / rel
            dst_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src_file, dst_file)
            assert sha256_file(src_file) == sha256_file(dst_file), f"Hash mismatch copying {rel}"

        # Pin generated JSON to LF so the split inputs and v1.0.0 ZIPs remain portable.
        out_ann = {"schemaVersion": ann_doc["schemaVersion"], "annotations": case_annotations[cname]}
        out_tr = {"schemaVersion": tr_doc["schemaVersion"], "translations": case_translations[cname]}
        (c_overlay / "annotations.json").write_text(
            json.dumps(out_ann, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
        )
        (c_overlay / "translations.json").write_text(
            json.dumps(out_tr, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
        )
        if sessions_doc is not None:
            out_titles = {"schemaVersion": sessions_doc["schemaVersion"], "sessions": case_session_titles[cname]}
            (c_overlay / "sessions.json").write_text(
                json.dumps(out_titles, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
            )
        (c_dir / "cases.json").write_text(
            json.dumps(case_groups[cname], indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
        )

        # Cross-verify written files belong strictly to this case
        case_sids = {json.loads(ln.decode("utf-8"))["id"] for ln in case_index_lines[cname]}
        for a in out_ann["annotations"]:
            assert a["sessionId"] in case_sids
        for t in out_tr["translations"]:
            for o in t["occurrences"]:
                assert o["sessionId"] in case_sids
        if sessions_doc is not None:
            for s in case_session_titles[cname]:
                assert s["sessionId"] in case_sids
        for g in case_groups[cname]:
            for s in g["sessionIds"]:
                assert s in case_sids

        occ_n = sum(len(t["occurrences"]) for t in out_tr["translations"])
        titles_n = len(case_session_titles[cname]) if sessions_doc is not None else 0
        print(
            f"[{cname}] sessions={len(case_rollouts[cname])} "
            f"annotations={len(out_ann['annotations'])} "
            f"translations={len(out_tr['translations'])} "
            f"occurrences={occ_n} "
            f"session_titles={titles_n}"
        )

    summary_titles = ", 77 session titles" if sessions_doc is not None else ""
    per_case_entries = sum(len(v) for v in case_translations.values())
    print(
        f"SPLIT VERIFICATION PASSED: 77 sessions, 34 annotations, "
        f"{len(raw_translations)} unique translations ({per_case_entries} per-case entries), "
        f"{total_occ_out} occurrences{summary_titles}, 0 errors."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
