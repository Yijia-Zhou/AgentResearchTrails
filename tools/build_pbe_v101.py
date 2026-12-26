#!/usr/bin/env python3
"""Rebuild only the PBE public materials from the pinned v1.0.0 Zenodo ZIP.

python -B tools/build_pbe_v101.py old.zip --out review/
Offline. Use Python 3.12 and zlib 1.4 for byte-for-byte reproduction.
Each published input is checked before its contents are interpreted.
"""

import argparse
import csv
import io
import json
import sys
import zipfile
import zlib
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ASSETS = TOOLS / "pbe_v101"
sys.path.insert(0, str(TOOLS))
from pbe_v101 import check_public as checks
from pbe_v101.check_public import require, sha

OLD_ROOT = "agentresearchtrails-pbe-materials-2026-12-09/"
OLD_ZIP = "80723d2fcfc9282bf69bb01ed77584d4e50b788078403ad836b9c211d3827ba9"
OLD_JOINED = "7f17f760dc242b96d1a907a95cd325722f5daf918089adcb205cd5b2ffa7754c"
ROOT = "agentresearchtrails-pbe-materials-v1.0.1"
ROUND3 = "PBE_round3_Lean_Windows_2026-12-01/"
CASE = "01 PBE 关联泛函/"
FOLDER = CASE + "第三轮完整交付包（分卷）/"
BASE = "PBE_round3_Windows_full_audited.zip"
PARTS = [f"{BASE}.{i:03d}" for i in range(1, 6)]
SIZE = 90 * 1024 * 1024


def text(path):
    return path.read_text(encoding="utf-8").encode("utf-8")


def doc(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def fingerprints(files):
    return {name: sha(data) for name, data in files.items()}


def sums(files):
    return "".join(f"{sha(files[n])}  {n}\n" for n in sorted(files)).encode("utf-8")


def unpack(data, digest, prefix, manifest):
    require(sha(data) == digest, "unexpected public input: " + prefix)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        files = {}
        for name in z.namelist():
            rel = name.removeprefix(prefix)
            require(name.startswith(prefix) and rel not in files and rel, name)
            files[rel] = z.read(name)
    inventory = files.pop(manifest)
    require(checks.manifest(inventory) == fingerprints(files), manifest)
    files[manifest] = inventory
    return files


def pack(files, prefix, method):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(prefix + name, (2026, 12, 26, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=method, compresslevel=6)
    return output.getvalue()


def split(joined):
    require(4 * SIZE < len(joined) <= 5 * SIZE, "expected five volumes")
    return {FOLDER + n: joined[i * SIZE:(i + 1) * SIZE] for i, n in enumerate(PARTS)}


def restore(joined):
    lines = [
        "PBE v1.0.1 共五卷。在本目录下任选一种方式合并，再核对大小与 SHA-256。",
        "Windows cmd.exe",
        "copy /b " + "+".join(PARTS) + " " + BASE,
        "PowerShell 校验",
        "Get-FileHash " + BASE + " -Algorithm SHA256",
        "POSIX",
        "cat " + " ".join(PARTS) + " > " + BASE,
        "sha256sum " + BASE,
        f"{len(joined)} bytes",
        "SHA-256 " + sha(joined),
    ]
    return ("\r\n".join(lines) + "\r\n").encode("utf-8-sig")


def migrate(old):
    refs = json.loads(text(ASSETS / "references.json"))
    require({row["path"] for row in refs} == checks.EXTERNAL, "reference set")
    require({n for n, b in old.items() if n.lower().endswith(".pdf") or
             b.startswith(b"%PDF-")} == checks.EXTERNAL, "unexpected PDFs")
    for row in refs:
        payload = old[row["path"]]
        require(len(payload) == row["bytes"] and sha(payload) == row["sha256"],
                row["path"])
    inner = {n: b for n, b in old.items() if n not in checks.EXTERNAL}
    for name in checks.REVISED | {"SHA256SUMS"}:
        inner[checks.PREVIOUS + name] = old[name]
    inner["references.json"] = doc(refs)
    inner["DFT-LICENSE"] = text(ASSETS / "DFT-LICENSE")
    inner["LICENSE-MIT"] = text(TOOLS.parent / "LICENSE-MIT")
    inner["provenance/check_public.py"] = text(ASSETS / "check_public.py")
    inner["README_ZH.md"] = (text(ASSETS / "edition.md") +
        "\n---\n\n以下为 v1.0.0 存档说明，历史路径和验收结论适用于原始环境。"
        "当前步骤以本文开头的 v1.0.1 说明为准。\n\n".encode() + old["README_ZH.md"])

    ps = old["verify-delivery.ps1"]
    begin = ps.index(b"$shell =")
    end = ps.index(b"if ($LASTEXITCODE", begin)
    require(b"check-historical-references.ps1" in ps[begin:end], "PowerShell entry")
    inner["verify-delivery.ps1"] = (
        ps[:begin] + b"& python -I -B (Join-Path $root 'provenance\\check_public.py')\n"
        + ps[end:])
    original = json.loads(old["round2/original_files.json"])["files"]
    inner[checks.INVENTORY] = doc(checks.reconcile(
        original, checks.previous(old["SHA256SUMS"]), refs))
    del inner["SHA256SUMS"]
    checks.check_evidence(inner.__getitem__, fingerprints(inner))
    inner["SHA256SUMS"] = sums(inner)
    return inner


def differences(before, after, prefix=""):
    def record(files, name):
        return (sha(files[name]), len(files[name])) if name in files else ("", "")

    for name in sorted(set(before) | set(after)):
        if before.get(name) != after.get(name):
            yield [prefix + name, *record(before, name), *record(after, name)]


def build(source, out):
    outer = unpack(source.read_bytes(), OLD_ZIP, OLD_ROOT, "SHA256SUMS.txt")
    old = unpack(b"".join(outer[FOLDER + n] for n in PARTS),
                 OLD_JOINED, ROUND3, "SHA256SUMS")
    new = migrate(old)
    joined = pack(new, ROUND3, zipfile.ZIP_DEFLATED)
    result = {n: b for n, b in outer.items() if n.startswith(CASE) and n.endswith(".zip")}
    require(len(result) == 4, "expected four companion ZIPs")
    for n in ["公开版说明.md", "公开版哈希对照.csv", "SHA256SUMS.txt", FOLDER + "还原说明.txt"]:
        result["history/v1.0.0/" + n] = outer[n]
    result.update(split(joined))
    result[FOLDER + "还原说明.txt"] = restore(joined)
    result["公开版说明.md"] = text(ASSETS / "edition.md")
    for n in ("references.json", "DFT-LICENSE", "LICENSE-MIT"):
        result[n] = new[n]
    table = io.StringIO()
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(["member", "v1.0.0 SHA-256", "v1.0.0 bytes", "v1.0.1 SHA-256", "v1.0.1 bytes"])
    writer.writerow([FOLDER + BASE, OLD_JOINED, 436152135, sha(joined), len(joined)])
    writer.writerows(differences(old, new, FOLDER + BASE + "!" + ROUND3))
    # A delta cannot contain its own digest or that of its enclosing manifest.
    listed = {k: v for k, v in outer.items() if k not in ("公开版哈希对照.csv", "SHA256SUMS.txt")}
    writer.writerows(differences(listed, result))
    result["公开版哈希对照.csv"] = table.getvalue().encode("utf-8-sig")
    result["SHA256SUMS.txt"] = sums(result)
    payload = pack(result, ROOT + "/", zipfile.ZIP_STORED)
    out.mkdir(parents=True, exist_ok=True)
    dest = out / (ROOT + ".zip")
    digest = sha(payload)
    with dest.open("xb") as f:
        f.write(payload)
    with Path(str(dest) + ".sha256").open("xb") as f:
        f.write(f"{digest}  {dest.name}\n".encode())
    print(f"{digest}  {dest.name} ({len(payload)} bytes)")
    print(f"{sha(joined)}  {BASE} ({len(joined)} bytes)")
    print(f"{len(new)} Round-3 files, zlib {zlib.ZLIB_RUNTIME_VERSION}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="v1.0.0 PBE materials ZIP")
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args()
    build(options.source, options.out)
