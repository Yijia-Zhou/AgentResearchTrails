"""Independent inspection, fresh-process staging and readback. No site or formal mode."""
import os
import subprocess
import secrets
import sys
import tempfile
from contextlib import suppress
from pathlib import Path

from release_prep import scope, edits, native, rescan, archive_rules
from release_prep.checks import require, Stop, digest, ordinary, fingerprint
from .catalog import PROJECT
from .contract import validate, encode
from .desk import current


def private_env(temp):
    env = {k:os.environ[k] for k in ("SystemRoot","WINDIR","SystemDrive","ComSpec") if k in os.environ}
    for k in ("HOME","USERPROFILE","TEMP","TMP","APPDATA","LOCALAPPDATA","XDG_CONFIG_HOME",
              "XDG_CACHE_HOME","XDG_DATA_HOME","CODEX_HOME","TMPDIR"):
        (temp / k).mkdir()
        env[k] = str(temp / k)
    env["PATH"] = str(Path(sys.executable).parent)
    if os.name == "nt":
        env.update(HOMEDRIVE=temp.drive, HOMEPATH=env["USERPROFILE"][2:])
        env["PATH"] += os.pathsep + str(Path(env["SystemRoot"]) / "System32")
    return env


def child(home, script, args, action):
    with tempfile.TemporaryDirectory(dir=home / "private") as td:
        result = subprocess.run([sys.executable, "-I", "-B", str(PROJECT / script), *args],
                                env=private_env(Path(td)), cwd=td, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=90)
    obj = validate(action, result.returncode, result.stdout, result.stderr)
    return result.returncode, obj


def denied(text, words):
    return any(x.casefold() in view.casefold()
               for view in archive_rules.variants(text) for x in words)


def check_bytes(plan, snap, note):
    issues, coverage = rescan.scan(snap, plan.source, plan.deny)
    # Inspect actual bytes even when an outer checksum, comparison or mirror is wrong.
    try:
        if denied(note.decode(), plan.deny):
            issues.add("RESIDUAL")
        for name,raw in snap.data.items():
            if denied(name, plan.deny):
                issues.add("RESIDUAL")
            for line in raw.splitlines():
                if denied(line.decode(), plan.deny):
                    issues.add("RESIDUAL")
                row = scope.document(line)
                for s in archive_rules.strings(row):
                    if denied(s, plan.deny):
                        issues.add("RESIDUAL")
    except Exception:
        issues.add("UNCHECKED")
    if note != plan.note:
        issues.add("SCOPE_CHANGED")
    try:
        require(edits.compare(plan.source, snap.data, plan.policy) == plan.stats["edits"], "FIDELITY")
        rows = native.view(snap.data)
        native.topology(plan.sel, rows, plan.answers["project replacement"])
        require(snap.data == plan.proposed, "FIDELITY")
    except Stop as exc:
        issues.update(exc.reasons)
    except Exception:
        issues.add("FIDELITY")
    if issues:
        raise Stop(*issues)
    require(coverage["scanned_members"] == plan.stats["files"]
            and coverage["physical_lines"] == plan.stats["lines"]
            and coverage["uncovered"] == coverage["residuals"] == 0, "UNCHECKED")


def inspect(home, folder, seal=None):
    plan,(reason,counts) = current(home)
    require(plan is not None, "NOT_RUN")
    scope.directory(folder)
    before = scope.identity(folder)
    require({p.name for p in folder.iterdir()} == {"logs","SCOPE.md"}, "MEMBER_SET")
    note,nid = scope.read_file(folder / "SCOPE.md")
    snap = scope.snapshot(folder / "logs")
    check_bytes(plan, snap, note)
    reread, status = current(home)
    require(plan.binding == reread.binding and (reason,counts) == status, "CHANGED")
    require(before == scope.identity(folder) and snap == scope.snapshot(folder / "logs")
            and (note,nid) == scope.read_file(folder / "SCOPE.md"), "CHANGED")
    require(reason == "READY", "DECISIONS")
    proof = dict(binding=plan.binding, files={k:digest(v) for k,v in snap.data.items()},
                 note=digest(note), identity=fingerprint([nid,snap.ids]))
    if seal is not None:
        require(encode(proof) == scope.read_file(seal)[0], "CHANGED")
    counts.update(checked_files=len(snap.data), checked_lines=counts["lines"], checked_notes=1)
    return ("VERIFIED",counts),proof


def stage_check(home, name):
    scope.safe_name(name)
    require(name.startswith("stage-"), "BAD_STAGE")
    return inspect(home, home / "private" / name)[0]


def deliver(home, action):
    private = home / "private"
    target = home / "review-copy"
    seal = private / "witness.json"
    if action == "check":
        require(os.path.lexists(target) and os.path.lexists(seal), "NO_COPY")
        try:
            return inspect(home, target, seal)[0]
        except Exception:
            # Preserve the failed copy and witness locally. Never replace an old result.
            # Windows cannot move a folder that is open elsewhere. Report the original reason anyway.
            with suppress(OSError):
                if ordinary(target, True):
                    target.rename(private / ("withdrawn-" + secrets.token_hex(10)))
            raise
    require(not os.path.lexists(target) and not os.path.lexists(seal), "OUTPUT_EXISTS")
    plan,result = current(home)
    if plan is not None:
        # A mandatory residual must take priority over outstanding review decisions.
        snap = scope.Snapshot(plan.proposed, {}, set(), set(plan.proposed))
        check_bytes(plan, snap, plan.note)
    if result[0] != "READY":
        return result
    stage = private / ("stage-" + secrets.token_hex(10))
    stage.mkdir()
    for name, raw in plan.proposed.items():
        file = stage / "logs" / name
        file.parent.mkdir(parents=True, exist_ok=True)
        with file.open("xb") as f:
            f.write(raw)
    with (stage / "SCOPE.md").open("xb") as f:
        f.write(plan.note)
    rc, obj = child(home, "workshop/worker.py", [home.name,stage.name], "check")
    if rc:
        raise Stop(*obj["reason_codes"])
    checked,proof = inspect(home, stage)
    require(obj["coverage"] == checked[1], "PROTOCOL_ERROR")
    # Only witness.json is active. Keep the proof private and inactive until
    # readback at the final location succeeds, even if both rollback moves fail.
    pending = private / ("pending-witness-" + secrets.token_hex(10) + ".json")
    with pending.open("xb") as stream:
        stream.write(encode(proof))
    moved = False
    try:
        require(not os.path.lexists(target), "OUTPUT_EXISTS")
        stage.rename(target)
        moved = True
        verified, _ = inspect(home, target, pending)
        require(not os.path.lexists(seal), "OUTPUT_EXISTS")
        pending.rename(seal)
        return verified
    except BaseException:
        reverted = not moved
        if moved:
            with suppress(OSError):
                target.rename(stage)
                reverted = True
        with suppress(OSError):
            held = (stage / "held-witness.json" if reverted
                    else private / ("held-witness-" + secrets.token_hex(10) + ".json"))
            pending.rename(held)
        raise
