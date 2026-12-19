"""Offline P2a review regression pack. Use a disposable source tree and a fresh prefix."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PROJECT), str(PROJECT / "tests")]
from install_workshop import install, unpack
from workshop_driver import Trial, check, operator
from workshop.contract import encode, receipt
from practice_host import invoke

BASE = PROJECT.parent
results = []


def record(label, ok, observed):
    results.append(ok)
    print("PASS" if ok else "FAIL", label, observed, flush=True)


def reason(obj):
    return (obj["reason_codes"] or [obj["status"]])[0]


def exercise(base, slot, data):
    install(data, slot, base)
    t = Trial(base, slot)
    t.choose("14:00:00")
    return t


def complete(t, values):
    t.fill(t.review(values[-2]))
    t.run("step", "READY")
    t.run("build", "VERIFIED")
    return t.run("check", "VERIFIED")


def stale(t, submitted, expected):
    before = (t.desk / "state.json").read_bytes()
    saved_sheet = t.sheet.read_bytes()
    t.sheet.write_bytes(submitted)
    result = reason(t.run("step", None))
    if result == "READY":
        t.run("build", "VERIFIED")
        return False, reason(t.run("check", "VERIFIED"))
    if result != "FORM_CHANGED":
        return False, result
    check(before == (t.desk / "state.json").read_bytes())
    t.run("build", "UNSAVED")
    check(not t.target.exists() and not (t.desk / "witness.json").exists())
    t.run("restore", expected)
    check(saved_sheet == t.sheet.read_bytes())
    return True, result


def sheets(prefix, data, values):
    slot = prefix + "-ref"
    t = exercise(BASE, slot, data)
    t.fill(values)
    rules = t.sheet.read_bytes()
    t.run("step", "PENDING")
    t.settings = values
    votes = t.review(values[-2])
    t.fill(votes)
    approved = t.sheet.read_bytes()
    t.sheet.write_bytes(b"\xef\xbb\xbf" + approved.replace(b"\n", b"\r\n"))
    t.run("step", "READY")
    t.run("build", "VERIFIED")
    good = t.run("check", "VERIFIED", True)
    record("fresh_bom_crlf", good["coverage"]["terms"] == 8, reason(good))

    # Identical slot, file names and visible review excerpts in different workspaces.
    for case in ("body", "rules", "version", "input_form", "rejection"):
        with tempfile.TemporaryDirectory(dir=BASE) as folder:
            base = Path(folder)
            shutil.copytree(PROJECT, base / "src")
            variant = data.copy()
            if case in ("body", "input_form"):
                name, = [n for n in data if "T14-00-00-" in n]
                check(data[name].count(b"conjecture yes") == 2)
                variant[name] = data[name].replace(b"conjecture yes", b"conjecture no!")
            if case == "version":
                with (base / "src/workshop/plan.py").open("ab") as fp:
                    fp.write(b"\n# Different test build\n")
            other = exercise(base, slot, variant)
            if case == "input_form":
                record(case, *stale(other, rules, "FILL_RULES"))
                continue
            other.rules(values[:-1] + ["unknown"] if case == "rules" else values)
            expected = "PENDING"
            if case == "rejection":
                other.fill(votes[:-1] + ["reject"])
                other.run("step", "REJECTED")
                expected = "REJECTED"
            record(case, *stale(other, approved, expected))
    return t, good


def variant(data, command, model=False, key=False):
    # The command is inert fixture text. Preserve the existing escaped unit marker.
    out = data.copy()
    if model:
        root, = [n for n in data if "T14-00-00-" in n]
        check(b"synthetic-model" in out[root])
        out[root] = out[root].replace(b"synthetic-model", b"Taylor", 1)
    if command:
        name, = [n for n in data if b'"function_call"' in data[n]]
        rows = out[name].splitlines(keepends=True)
        index, = [i for i, line in enumerate(rows) if b'"function_call"' in line]
        row = json.loads(rows[index])
        payload = row["payload"]
        args = payload["arguments"].replace("echo ", "echo " + command + " ", 1)
        if key:
            args = args.replace('"cmd"', r'"\u0063md"')
        check(json.loads(args)["cmd"].startswith("echo " + command.replace(r"\u006c", "l")))
        payload["arguments"] = args
        rows[index] = encode(row)
        out[name] = b"".join(rows)
    return out


def terms(prefix, data, values):
    escaped = r"Tay\u006cor series"
    for label, cmd, model, key, expected in (
        ("plain", "Taylor series", False, False, 9),
        ("escaped", escaped, False, False, 9),
        ("mixed", escaped + " Taylor series", False, False, 10),
        ("metadata", "", True, False, 0),
        ("cancel", escaped, True, False, 0),
        ("inner-key", "cmd series", False, True, 0),
    ):
        t = exercise(BASE, prefix + "-" + label, variant(data, cmd, model, key))
        t.settings = values[:-2] + ["cmd", values[-1]] if key else values
        t.fill(t.settings)
        result = reason(t.run("step", None))
        if result == "PENDING":
            verified = complete(t, t.settings)
            count = verified["coverage"]["terms"]
            if cmd:
                check(t.text().count("/payload/arguments/cmd | col ") == 1 + cmd.count("series"))
            record(label, count == expected, "VERIFIED/" + str(count))
        else:
            check(not t.target.exists() and not (t.desk / "witness.json").exists())
            record(label, expected == 0 and result == "TERM_SCOPE", result)


def host(t, good):
    c = good["coverage"]
    pending = dict(c, pending=1, checked_files=0, checked_lines=0, checked_notes=0)
    for label, action, state, counts in (
        ("root_pairs", "check", "VERIFIED", dict(c, edit_groups=10)),
        ("category_pairs", "check", "VERIFIED", dict(c, edit_groups=14)),
        ("no_pairs", "check", "VERIFIED", dict(c, edit_groups=20)),
        ("field_limit", "check", "VERIFIED", dict(c, names=22, edits=35, edit_groups=26)),
        ("check_choose", "check", "CHOOSE", None),
        ("check_pending", "check", "PENDING", pending),
        ("status_title", "status", "AMBIGUOUS_TITLE", None),
    ):
        code, obj = receipt(action, state, counts)
        fake = subprocess.CompletedProcess([], code, encode(obj), b"")
        with patch.object(subprocess, "run", return_value=fake):
            rc, answer = invoke([action, t.name])
        ok = (rc == 2 and answer["status"] == "UNVERIFIED"
              and answer["reason_codes"] == ["PROTOCOL_ERROR"] and answer["coverage"] is None)
        record(label, ok, reason(answer))


if __name__ == "__main__":
    archive, prefix = Path(sys.argv[1]), sys.argv[2]
    data, values = unpack(archive), operator(archive)
    t, good = sheets(prefix, data, values)
    terms(prefix, data, values)
    host(t, good)
    print("TOTAL", sum(results), "of", len(results), "PASS")
    raise SystemExit(0 if all(results) and len(results) == 19 else 1)
