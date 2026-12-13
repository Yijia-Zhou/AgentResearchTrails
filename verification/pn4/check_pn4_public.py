"""Structural replay for Zenodo 25047013, adapted from its crosscheck.py.

No Lean invocation, archive extraction or execution of downloaded programs.
The parsers target the pinned v1.0.0 serialization, not general Lean syntax.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile
import zlib

MATERIALS = "7c456df7d95bd5e758fdcbbc487186da82884ca29b8a03cd8a2630cecc10c4d5"
LEAN = "b2bdf136e0e4b2bcc5eb787ccd7d58c662d6d283351ca3b9959d32cf37670ed4"
REVIEW = "e33248ff2f133b1eefe4c3523bde6cd5e487a90741ad9257be2c0273f76e9b96"
LEAN_NAME = "PN4_Lean4_verified_7051735e4e8c.zip"
REVIEW_NAME = "PN4_global_independent_review.zip"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inputs(path):
    check(path.stat().st_size == 91474024, "Unexpected materials ZIP size")
    data = path.read_bytes()
    check(digest(data) == MATERIALS, "Unexpected materials ZIP SHA-256")
    with zipfile.ZipFile(io.BytesIO(data)) as outer:
        def member(filename):
            found = [n for n in outer.namelist() if n.endswith("/" + filename)]
            check(len(found) == 1, filename)
            return outer.read(found[0])

        entries = member("SHA256SUMS.txt").decode("utf-8-sig").splitlines()
        check(len(entries) == 18, "Outer inventory")
        for line in entries:
            expected, name = line.split("  ", 1)
            check(digest(member(name)) == expected, name)
        lean, review = member(LEAN_NAME), member(REVIEW_NAME)
        check(digest(lean) == LEAN and digest(review) == REVIEW, "Inner ZIP hashes")
        table = member("公开版哈希对照.csv").decode("utf-8-sig")
        mapping = {}
        for before, after, _, _, location in csv.reader(io.StringIO(table)):
            marker = "/" + LEAN_NAME + "!pn4_lean/"
            if marker in location:
                key = location.split(marker, 1)[1]
                check(key not in mapping, key)
                mapping[key] = (before, after)
        return lean, review, mapping


def inventory(z, mapping):
    manifest = json.loads(z.read("SHA256.json"))
    names = z.namelist()
    check(len(names) == len(set(names)) and set(manifest) | {"SHA256.json"} == set(names),
          "Manifest inventory")
    for name, expected in manifest.items():
        check(digest(z.read(name)) == expected, name)
    frozen = json.loads(z.read("audit/frozen-source.json"))
    changed = 0
    for name, old in frozen.items():
        public = manifest["pn4_lean/" + name]
        if old != public:
            check(not name.endswith(".lean") and mapping.get(name) == (old, public), name)
            changed += 1
    check(len(frozen) == 420 and changed == 16, "Frozen inventory")
    return manifest, frozen


def receipts(z, manifest):
    def rows(name):
        return list(map(json.loads, z.read("audit/" + name + "-receipts.jsonl").splitlines()))

    tree = rows("tree")
    records = {r["module"]: r for r in tree}
    sources = {Path(n).stem: n for n in manifest
               if n.startswith("generated-tree/") and n.endswith(".lean")}
    check(len(records) == len(tree) and set(sources) == set(records), "Module coverage")
    for name, r in records.items():
        check(manifest[sources[name]] == r["source_sha256"]
              and r["measurement"]["exit_code"] == 0, name)
    root = json.loads(z.read("audit/RootRecheck.json"))
    check(root["exit_code"] == 0 and
          root["merged_all_olean_sha256"] == records["MergedAll"]["object_sha256"], "Root receipt")
    numerical = rows("numerical")
    sectors = {}
    for bank in ("strict", "domain", "weights"):
        batches = [r for r in numerical if r["bank"] == bank]
        end = 0
        for batch in batches:
            saved = batch["receipt"]
            check(batch["first"] == end and batch["count"] > 0 and
                  batch["count"] == saved.get("count", saved.get("record_count")), bank)
            end += batch["count"]
        sectors[bank] = [len(batches), end]
    check(sum(s[0] for s in sectors.values()) == len(numerical), "Numerical inventory")
    return sources, records["MergedAll"], sectors


def pairs(s):
    return tuple((int(a), int(b)) for a, b in re.findall(rb'\((-?\d+),(-?\d+)\)', s))


cut_re = re.compile(rb'namespace PN4\.BankArchive\.Chunk(\d+)\s+.*?def input : Box := (\[[^\n]+\])\s+private def inputKey : Nat := (\d+)\s+private noncomputable def shape : Shape := \(BankGlue\.unpackShape (\d+) 0x([0-9a-f]+)\)', re.S)
token = re.compile(rb'split_safe \(b := (\[[^\]]+\])\) \(by decide \+kernel\) \((\d+):Fin 8\)|PN4\.(?:BankArchive\.(Chunk\d+)|Archive\.(Merge\d+))\.safe')
table = bytes.maketrans(b'0123456789a', bytes(range(11)))


def parse_sources(z, sources):
    chunks, joins = {}, {}
    for module, path in sources.items():
        src = z.read(path)
        if module.startswith("BankGroup"):
            matches = cut_re.findall(src)
            check(len(matches) == src.count(b"namespace PN4.BankArchive.Chunk")
                  == src.count(b"theorem safe : BoxSafe input"), module)
            for cut, b, key, size, encoded in matches:
                box = pairs(b)
                value = sum(((lo+16384) + ((hi+16384) << 16)) << (32*j)
                            for j, (lo, hi) in enumerate(box))
                check(len(box) == 8 and int(key) == value, "Endpoint key")
                check(int(size) == len(encoded) and set(encoded) <= set(b"0123456789a"), "Shape")
                name = "Chunk" + cut.decode()
                check(name not in chunks, name)
                chunks[name] = (box, encoded.translate(table))
        else:
            body = re.search(rb"^theorem safe : BoxSafe input := (.+)$", src, re.M)[1]
            matches = token.findall(body)
            check(len(matches) == body.count(b"split_safe") + body.count(b".safe"), module)
            check(2 * sum(bool(m[0]) for m in matches) + 1 == len(matches), "Binary tree")
            joins[module] = (pairs(re.search(rb"^def input : Box := (.+)$", src, re.M)[1]), matches)
    return chunks, joins


def traverse(raw, chunks, joins):
    # The first eight levels are implicit in the independent certificate.
    root = ((0,16384), (0,10240), (0,16384), (-10240,10240),
            (-16384,16384), (-16384,16384), (-4736,4736), (-4736,4736))
    offset = top = 0
    seen = set()

    def visit(name, box, depth):
        nonlocal offset
        check(name not in seen, "Reused node " + name)
        seen.add(name)
        if name in chunks:
            bbox, chunk = chunks[name]
            check(depth >= 8 and box == bbox and raw.startswith(chunk, offset), name)
            offset += len(chunk)
            return
        bbox, body = joins[name]
        check(bbox == box and (name == "MergedAll" or int(name[5:]) == offset), name)
        seq = iter(body)

        def step(box, dep):
            nonlocal offset, top
            bound, ax, cut, sub = next(seq)
            if not bound:
                visit((cut or sub).decode(), box, dep)
                return
            axis = int(ax)
            check(pairs(bound) == box and 0 <= axis < 8, "Split geometry")
            if dep < 8:
                check(axis == max(range(8), key=lambda j: box[j][1] - box[j][0]), "Top split")
                top += 1
            else:
                check(raw[offset] == axis, "Split byte")
                offset += 1
            lo, hi = box[axis]
            mid = (lo + hi) // 2
            for interval in ((lo, mid), (mid, hi)):
                step(box[:axis] + (interval,) + box[axis+1:], dep+1)

        step(box, depth)
        check(next(seq, None) is None, "Excess proof tokens")

    visit("MergedAll", root, 0)
    check(offset == len(raw) and top == 255 and len(seen) == len(joins)+len(chunks), "Coverage")
    return top


def depth_check(raw, chunks):
    for name, (_, chunk) in chunks.items():
        slots = 1
        for tag in chunk:
            check(slots > 0, name)
            slots += 1 if tag < 8 else -1
        check(slots == 0, name)
    deepest = roots = 0
    stack = []
    for tag in raw:
        if not stack:
            roots += 1
            stack.append(8)
        depth = stack.pop()
        if tag < 8:
            stack.extend((depth+1, depth+1))
        else:
            deepest = max(deepest, depth)
    check(not stack and roots == 256, "Prefix forest")
    return deepest


def verify(path):
    lean, review, mapping = inputs(path)
    with zipfile.ZipFile(io.BytesIO(lean)) as z:
        manifest, frozen = inventory(z, mapping)
        check(z.read("pn4_global_review/" + REVIEW_NAME) == review, "Independent review copy")
        sources, root, sectors = receipts(z, manifest)
        chunks, joins = parse_sources(z, sources)
        overview = json.loads(z.read("OVERVIEW.json"))
    with zipfile.ZipFile(io.BytesIO(review)) as independent:
        with zipfile.ZipFile(io.BytesIO(independent.read("PN4_global_certificate.zip"))) as inner:
            raw = zlib.decompress(inner.read("global.tree.z"))
    top = traverse(raw, chunks, joins)
    depth = depth_check(raw, chunks)
    counts = {name: raw.count(bytes([tag])) for tag, name in
              ((8, "strict"), (9, "domain"), (10, "cap"))}
    check(all(counts[k] == overview["counts"][k+"_leaves"] for k in counts), "Leaf counts")
    check(all(counts[k] == sectors[k][1] for k in ("strict", "domain")), "Bank coverage")
    return dict(zip_sha256=LEAN, manifest_count=len(manifest), frozen_count=len(frozen),
                input_zip_sha256=REVIEW, original_tree_sha256=digest(raw), bytes_confirmed=len(raw),
                top_splits=top, subtrees=len(chunks), join_modules=len(joins), modules=len(sources),
                original_depth=depth, leaves=counts, numerical=sectors,
                root_sha256=root["source_sha256"], recorded_olean_sha256=root["object_sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("materials", type=Path)
    parser.add_argument("--expect", type=Path, help="Compare all fields with a saved JSON receipt")
    args = parser.parse_args()
    result = verify(args.materials)
    if args.expect:
        check(result == json.loads(args.expect.read_text(encoding="utf-8")), "Receipt mismatch")
    print(json.dumps(result, indent=2))
