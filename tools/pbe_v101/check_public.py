"""Offline public edition checks for an unpacked PBE v1.0.1 Round-3 archive."""

import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

PREVIOUS = "provenance/v1.0.0/"
PREVIOUS_SHA = "ee819289a938165721d2908cdd9fd1345c8f61cdb9be3188b5856763a5ab994d"
INVENTORY = "round2/public_files.json"
EXTERNAL = {
    "materials/molecule/khanna_author.pdf",
    "materials/molecule/khanna_si.pdf",
    "materials/sources/PB23s.pdf",
    "materials/sources/XCVerifier.pdf",
}
SUBSTITUTED = {
    "audit_trail.jsonl", "docs/replay.md", "reproduce.sh",
    "results/manifest.json", "results/molecule_events.jsonl",
    "results/molecule_provenance.json", "results/replay.json",
}
REVISED = {"README_ZH.md", "verify-delivery.ps1"}
ADDED = {
    PREVIOUS + name for name in REVISED | {"SHA256SUMS"}
} | {INVENTORY, "provenance/check_public.py", "references.json", "DFT-LICENSE", "LICENSE-MIT"}

# Ordered targets of the 15 redacted links in each A report. Keep the
# historical reports intact. Only local public paths are listed here.
A_LINKS = [
    "dist/pbe_c6_replay_minimal.zip", "dist/pbe_c6_replay_minimal.zip.sha256",
    "package_replay.json", "certificate_package/SPEC.md", "original_files.json",
    "certificate_package/reference/correspondence.json", "molecules/n2/fixed_s_negative.csv",
    "n2_real_tail.json", "molecules/regions.csv", "molecules/paired.csv",
    "molecules/README_ZH.md", "case/case.md", "case/event_index.json",
    "case/native_jumps.json", "README_ZH.md",
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def manifest(data):
    result = {}
    for line in data.decode("utf-8-sig").splitlines():
        digest, name = line.split("  ", 1)
        require(re.fullmatch("[0-9a-f]{64}", digest), "invalid digest")
        require(name not in result and "\\" not in name and ":" not in name and
                not set(name.split("/")) & {"", ".", ".."}, "invalid path: " + name)
        result[name] = digest
    return result


def previous(data):
    require(sha(data) == PREVIOUS_SHA, "wrong v1.0.0 inventory")
    return manifest(data)


def reconcile(originals, prior, references):
    """Rebuild the 93-row public view from the pinned v1.0.0 inventory."""
    source = {row["path"]: row["sha256"] for row in originals}
    require(len(originals) == len(source) == 93, "round-one inventory")
    require(len(references) == 4 and {r["path"] for r in references} == EXTERNAL,
            "reference set")
    for ref in references:
        require(ref["sha256"] == source[ref["path"]] == prior[ref["path"]],
                "reference fingerprint: " + ref["path"])
    changed = {n for n, h in source.items() if h != prior[n]}
    require(changed == SUBSTITUTED, "unexpected historical substitution")
    rows = []
    for name, digest in sorted(source.items()):
        status = "external" if name in EXTERNAL else (
            "v1.0.0-public" if name in SUBSTITUTED else "unchanged")
        rows.append(dict(path=name, status=status, historicalSha256=digest,
                         publicSha256=None if name in EXTERNAL else prior[name]))
    return rows


def check_evidence(read, current):
    def obj(path):
        return json.loads(read(path).decode("utf-8-sig"))

    prior = previous(read(PREVIOUS + "SHA256SUMS"))
    require(set(current) == (set(prior) - EXTERNAL) | ADDED, "public file set")
    for name, expected in prior.items():
        if name in EXTERNAL:
            continue
        target = PREVIOUS + name if name in REVISED else name
        require(current[target] == expected, "v1.0.0 bytes changed: " + target)
    originals = obj("round2/original_files.json")["files"]
    rows = reconcile(originals, prior, obj("references.json"))
    require(obj(INVENTORY) == rows, "public inventory mismatch")

    review = "round2/dist/pbe_c6_independent_review_B.zip"
    minimal = "round3/sources/independent_review/input/pbe_c6_replay_minimal.zip"
    require(current[minimal] == current["round2/dist/pbe_c6_replay_minimal.zip"],
            "minimal mirror")
    for path, prefix, count in [(review, "round3/sources/", 47),
                                (minimal, "round3/sources/minimal/", 28)]:
        with zipfile.ZipFile(io.BytesIO(read(path))) as archive:
            names = [n for n in archive.namelist() if not n.endswith("/")]
            require(len(names) == len(set(names)) == count, path)
            for n in names:
                require(sha(archive.read(n)) == current[prefix + n], path + "!" + n)

    ref = "round3/sources/minimal/reference/"
    history = obj(ref + "correspondence.json")["historical_files"]
    original_hash = {row["path"]: row["sha256"] for row in originals}
    require(len(history) == 17, "historical correspondence")
    for n, h in history.items():
        require(original_hash[n] == h and current[n] == current[ref + n], "mirror: " + n)
    sources = obj(ref + "results/manifest.json")["source_hashes"]
    require(len(sources) == 13 and all(current[n] == h for n, h in sources.items()),
            "source manifest")
    steps = obj("round2/case/event_index.json")["steps"]
    events = [entry for step in steps for entry in step["files"]]
    require(len(events) == 19 and all(current[e["path"]] == e["sha256"] for e in events),
            "event references")
    for name in ("A_candidate_as_supplied.txt", "A_original_final_reply.txt"):
        require(read("provenance/" + name).count(b"]([local path]") == len(A_LINKS) == 15
                and all("round2/" + path in current for path in A_LINKS), name)


def verify(root):
    paths = {}
    for p in root.rglob("*"):
        require(not p.is_symlink(), "symlink: " + p.name)
        if p.is_file() and p != root / "SHA256SUMS":
            paths[p.relative_to(root).as_posix()] = p
    expected = manifest((root / "SHA256SUMS").read_bytes())
    require(set(paths) == set(expected), "unlisted or missing files")
    for name, path in paths.items():
        with path.open("rb") as stream:
            h = hashlib.sha256()
            for chunk in iter(lambda: stream.read(1 << 20), b""):
                h.update(chunk)
        require(h.hexdigest() == expected[name], "file changed: " + name)
    check_evidence(lambda name: paths[name].read_bytes(), expected)
    print(f"PUBLIC PASS ({len(paths)} files). Round one: 82 unchanged, "
          "7 historical public substitutions, 4 external PDFs (metadata only).")
    print("Private originals and external PDF contents were not checked.")


if __name__ == "__main__":
    verify(Path(__file__).resolve().parents[1])
