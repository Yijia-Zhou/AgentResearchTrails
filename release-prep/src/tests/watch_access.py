"""Test-only read guard. Run the real CLI under a byte fence before confirmation."""
import builtins
import io
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import practice
import subprocess
import runpy

inbox = ROOT.parent / "exercises" / sys.argv[2] / "inbox"
report = Path(sys.argv[3])
worker = sys.argv[1] == "worker"
allowed = set(sys.argv[5:] if worker else sys.argv[4:])
events = dict(first=0, bytes=0, bodies=0, violations=0)
original = io.open
inside = False


def stop():
    events["violations"] += 1
    raise RuntimeError("ACCESS")


def target(p):
    if isinstance(p,(str,os.PathLike)):
        path = Path(p).absolute()
        if path.is_relative_to(inbox) and path.name != "session_index.jsonl":
            return path


def audit(event,args):
    if event == "open" and not inside and target(args[0]):
        stop()


class Fence:
    def __init__(self, f):
        self.f, self.eol = f, False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.f.close()

    def fileno(self):
        return self.f.fileno()

    def read(self, n):
        if n != 1 or self.eol:
            stop()
        b = self.f.read(1)
        events["bytes"] += len(b)
        if b == b"\n":
            self.eol = True
            events["first"] += 1
        return b


def guarded(p, mode="r", buffering=-1, *args, **kwargs):
    global inside
    path = target(p)
    if not path:
        return original(p, mode, buffering, *args, **kwargs)
    if mode != "rb":
        stop()
    inside = True
    try:
        if buffering == 0:
            return Fence(original(p, mode, buffering, *args, **kwargs))
        if not any(path.name.endswith("-"+sid+".jsonl") for sid in allowed):
            stop()
        events["bodies"] += 1
        return original(p, mode, buffering, *args, **kwargs)
    finally:
        inside = False


sys.addaudithook(audit)
io.open = builtins.open = guarded
launch = subprocess.run


def trace_worker(args, **kwargs):
    if Path(args[3]).name == "worker.py":
        sub = report.with_name("worker.json")
        args = args[:3] + [__file__, "worker", args[4], str(sub), args[5], *sorted(allowed)]
    return launch(args, **kwargs)


subprocess.run = trace_worker
try:
    if worker:
        sys.argv = [str(ROOT/"workshop/worker.py"),sys.argv[2],sys.argv[4]]
        runpy.run_path(sys.argv[0],run_name="__main__")
    else:
        code = practice.main(sys.argv[1:3])
finally:
    report.write_text(json.dumps(events), encoding="utf-8")
sys.exit(code)
