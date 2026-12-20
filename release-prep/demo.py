"""Build or verify one fixed, fictional research trail. Standard library only."""
import json
import os
from pathlib import Path
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
sys.path[:0] = [str(SRC), str(SRC / "tests")]

from install_workshop import unpack, install
from workshop_driver import Trial, operator
from release_prep.checks import Stop, digest, require
from release_prep import archives, scope
from workshop.delivery import denied
from reading import reading_page

FIXTURE = ROOT / "examples/smooth-functions.zip"
OUTPUT = ROOT / "reading"
# Only these tool files are copied into each disposable exercise.
CODE = """practice.py practice_host.py
release_prep/__init__.py release_prep/checks.py release_prep/archive_rules.py
release_prep/archives.py release_prep/edits.py release_prep/native.py
release_prep/rescan.py release_prep/scope.py release_prep/tokens.py
workshop/__init__.py workshop/catalog.py workshop/contract.py workshop/delivery.py
workshop/desk.py workshop/plan.py workshop/worker.py
tests/install_workshop.py tests/workshop_driver.py tests/watch_access.py
tests/check_workshop.py tests/check_workshop_review.py reading.py""".split()


def copy_code(base):
    for name in CODE:
        dest = base / "src" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as f:
            f.write(scope.read_file(SRC / name)[0])


def replay(base):
    # This scripted path cannot approve or reuse a human worksheet.
    data = unpack(FIXTURE)
    with zipfile.ZipFile(FIXTURE) as z:
        require(z.read("p2a-workshop/OWNER.md") == scope.read_file(ROOT / "examples/OWNER.md")[0], "CARD")
    settings = operator(FIXTURE)
    name = "scripted"
    install(data, name, base)
    t = Trial(base, name)
    t.choose("14:00:00")
    t.rules(settings)
    votes = t.review(settings[-2])
    t.fill(votes[:-1]+["defer"])
    t.run("step", "PENDING")
    pending = t.run("status", "PENDING")["coverage"]
    require(pending["pending"] == 1 and not t.target.exists(), "PAUSE")
    t.fill(votes)
    t.run("step", "READY")
    t.run("build", "VERIFIED")
    receipt = t.run("check", "VERIFIED", adapter=True)
    counts = receipt["coverage"]
    require(receipt["next_step"] == "HUMAN_REVIEW", "REVIEW")
    snap = scope.snapshot(t.target / "logs")
    logs = snap.data
    note = scope.read_file(t.target / "SCOPE.md")[0]
    # This reference is only read after verification. It supplies no choices.
    with zipfile.ZipFile(FIXTURE) as z:
        oracle = json.loads(z.read("p2a-workshop/test-only/expected.json"))
    require(not snap.issues and oracle["candidate_members"] == {
        n:dict(sha256=digest(b), bytes=len(b)) for n,b in logs.items()}, "REFERENCE")
    require(counts["edits"] == oracle["physical_edits"] and counts["terms"] ==
            oracle["remaining_mathematical_Taylor_occurrences"], "COUNTS")
    # Change a sign in the recorded proof of the disposable copy and require rejection.
    # The question in this session contains the exponent too, so select the answer.
    key, = [n for n,b in logs.items() if b"e^{-t}" in b]
    lines = logs[key].splitlines(keepends=True)
    proof, = [i for i,b in enumerate(lines) if json.loads(b)["payload"].get("role") == "assistant"]
    lines[proof] = lines[proof].replace(b"e^{-t}", b"e^{+t}", 1)
    (t.target / "logs" / key).write_bytes(b"".join(lines))
    failure = t.run("check", "FIDELITY")
    require(failure["status"] == "FAIL" and not t.target.exists(), "NEGATIVE_CONTROL")
    return logs, note, counts, settings[:8:2]


def sidecar(name, data):
    return (digest(data)+"  "+name+"\n").encode("ascii")


def products(logs, note, counts):
    license_text = scope.read_file(ROOT / "LICENSE")[0].decode("utf-8")
    page = reading_page(logs, note, counts, license_text)
    result = {"index.html":page, "package/SCOPE.md":note + (
        "\n## Additional scripted demonstration\n\n"
        "The preceding note covers the log exercise. The demo separately checks the "
        "fixed local reading page, the two archives and their checksum files against a "
        "fresh replay of the same fictional inputs. It simulates review decisions. "
        "No real-data privacy scan or human publication approval took place.\n").encode()}
    for name, root, table in (("logs.zip","codex-home",logs),("site.zip","dist",{"index.html":page})):
        data = archives.pack(root, table)
        result["package/"+name] = data
        result["package/"+name+".sha256"] = sidecar(name,data)
    return result


def verify(actual, reference, words):
    require(set(actual) == set(reference), "MEMBER_SET")
    for key, data in actual.items():
        if key.endswith(".zip"):
            name = key.split("/")[-1]
            require(actual[key+".sha256"] == sidecar(name,data), "CHECKSUM")
            members, comment, notes = archives.unpack(data, "dist" if name=="site.zip" else "codex-home")
            require(not comment and not any(notes.values()), "COMMENT")
        else:
            members = {key:data}
        for path, raw in members.items():
            require(not denied(path,words) and not denied(raw.decode("utf-8"),words), "RESIDUAL")
    require(actual == reference, "CONTENT_CHANGED")


def expect_rejection(reference, words):
    altered = dict(reference)
    page = altered["index.html"] + b"\n" + words[2].encode("utf-8")
    name = "package/site.zip"
    altered[name] = archives.pack("dist", {"index.html":page})
    altered[name+".sha256"] = sidecar("site.zip", altered[name])
    try:
        verify(altered, reference, words)
    except Stop as e:
        require(e.reasons == ("RESIDUAL",), "NEGATIVE_CONTROL")
    else:
        raise Stop("NEGATIVE_CONTROL")


def read_tree(folder, expected):
    scope.directory(folder)
    require({p.name for p in folder.iterdir()} == {"index.html","package"}, "MEMBER_SET")
    package = scope.directory(folder/"package")
    require({"package/"+p.name for p in package.iterdir()} == set(expected)-{"index.html"}, "MEMBER_SET")
    return {n:scope.read_file(folder/n)[0] for n in expected}


def execute(check_only):
    if check_only:
        require(os.path.lexists(OUTPUT), "NO_COPY")
    else:
        require(not os.path.lexists(OUTPUT), "OUTPUT_EXISTS")
    with tempfile.TemporaryDirectory(prefix="rp-") as td:
        base = Path(td)
        copy_code(base)
        logs, note, counts, words = replay(base)
        reference = products(logs, note, counts)
    verify(reference, reference, words)
    expect_rejection(reference, words)
    if not check_only:
        with tempfile.TemporaryDirectory(dir=ROOT,prefix=".stage-") as tmp:
            draft = Path(tmp)/"output"
            (draft/"package").mkdir(parents=True)
            for name, data in reference.items():
                (draft/name).write_bytes(data)
            verify(read_tree(draft,reference),reference,words)
            require(not os.path.lexists(OUTPUT), "OUTPUT_EXISTS")
            draft.rename(OUTPUT)
    verify(read_tree(OUTPUT,reference),reference,words)
    print("Synthetic replay | scripted decisions | offline")
    print("Selected {selected}/{available} sessions. Checked {checked_files} files, {checked_lines} lines.".format(**counts))
    print("Replaced {edit_groups} groups ({edits} edits). Kept {term_groups} groups ({terms} occurrences).".format(**counts))
    print("Rejected changed exponent (FIDELITY) and rehashed site with a fictional marker (RESIDUAL).")
    print("SYNTHETIC_MATCH | Local reading copy: reading/index.html")
    print("Production scans: not run. Publication authorized: false. Publication performed: false.")


def main(args):
    if args not in ([],["check"]):
        print("Usage: python -I -B demo.py [check]")
        return 0 if args in (["-h"],["--help"]) else 2
    try:
        execute(bool(args))
        return 0
    except Stop as e:
        if e.reasons == ("OUTPUT_EXISTS",):
            print("OUTPUT_EXISTS | Run demo.py check or start in a fresh extraction.")
        elif e.reasons == ("NO_COPY",):
            print("NO_COPY | Run demo.py first to build the reading copy.")
        else:
            print("STOP | " + ", ".join(sorted(e.reasons)))
    except Exception:
        print("STOP | The synthetic example could not be verified. Use a clean extraction.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
