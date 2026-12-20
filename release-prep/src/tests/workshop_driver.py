"""Offline operator simulation. OWNER is used only by the test driver."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import zipfile

from install_workshop import PROJECT, unpack, install
from workshop.contract import validate
from workshop.delivery import private_env
from release_prep.checks import require


def check(test):
    if not test:
        raise AssertionError("unexpected synthetic result")


def operator(archive):
    with zipfile.ZipFile(archive) as z:
        card = z.read("p2a-workshop/OWNER.md").decode()
    cells = [[x.strip() for x in line.split("|")[1:3]]
             for line in card.splitlines() if line.startswith("|")][-4:]
    settings = [item for (key,value),n in zip(cells, [1,2,1,1])
                for item in (" ".join(key.split()[-n:]), value)]
    return settings + [re.search(r"Flag the word (\S+)",card)[1],"yes"]


class Trial:
    def __init__(self, root, name, guard=True):
        self.name = name
        self.home = root / "exercises" / name
        self.desk = self.home / "private"
        self.sheet = self.desk / "worksheet.txt"
        self.target = self.home / "review-copy"
        self.evidence = root / "observations" / name
        self.evidence.mkdir(parents=True)
        self.guard = guard
        self.allow = []
        self.log = []
        self.n = 0

    def run(self, action, expected, adapter=False):
        self.n += 1
        d = self.evidence / str(self.n)
        d.mkdir()
        guard = self.guard and not adapter
        script = "practice_host.py" if adapter else "tests/watch_access.py" if guard else "practice.py"
        args = [sys.executable,"-I","-B",self.home.parents[1]/"src"/script, action,self.name]
        if guard:
            args += [d/"reads.json", *self.allow]
        start = time.perf_counter()
        result = subprocess.run(args, cwd=d, stdin=subprocess.DEVNULL, capture_output=True,
                                env=private_env(d), timeout=90)
        info = dict(action=action, seconds=round(time.perf_counter()-start,3), exit=result.returncode)
        if guard:
            events = json.loads((d/"reads.json").read_text("utf8"))
            check(events["violations"] == 0 and (self.allow or not events["bodies"]))
            info.update(events)
            if (d/"worker.json").exists():
                worker = json.loads((d/"worker.json").read_text("utf8"))
                check(not worker["violations"] and worker["bodies"] > 0)
                info["worker"] = worker
        obj = validate(action, result.returncode, result.stdout, result.stderr)
        label = (obj["reason_codes"] or [obj["status"]])[0]
        info["result"] = label
        self.log.append(info)
        (self.evidence/"steps.json").write_text(json.dumps(self.log), encoding="utf8")
        if expected:
            check(label in (expected if isinstance(expected,tuple) else (expected,)))
        return obj

    def text(self):
        return self.sheet.read_text("utf8")

    def fill(self, values):
        lines = self.text().split("\n")
        slots = [i for i,l in enumerate(lines) if l.startswith(">> ")]
        check(len(slots) == len(values))
        for i,value in zip(slots,values):
            lines[i] = lines[i].split(" = ",1)[0]+" = "+value
        self.sheet.write_bytes("\n".join(lines).encode())

    def choose(self, timestamp, ambiguous=False):
        self.run("step","CHOOSE")
        lines = self.text().splitlines()
        roots = [i for i,l in enumerate(lines) if l.startswith("#")]
        line, = [i for i in roots if timestamp in lines[i]]
        if ambiguous:
            self.fill([json.JSONDecoder().raw_decode(lines[line+1].strip())[0]])
            self.run("step","AMBIGUOUS_TITLE")
        self.fill([lines[line].split()[0]])
        self.run("step","CONFIRM")
        self.allow = [l.split()[-1] for l in self.text().splitlines()
                      if l.startswith(("#","   child "))]
        self.fill(["include"])
        self.run("step","FILL_RULES")

    def rules(self, settings):
        self.settings = settings
        self.fill(settings)
        return self.run("step","PENDING")

    def review(self, term):
        choices = []
        for line in self.text().split("\n"):
            if line.startswith(">> "):
                choices.append(line.split()[2])
        check("keep" in choices and "replace" in choices)
        # Simulate separate decisions on the displayed copies, never a CLI bulk mode.
        groups = self.text().split("\n\n")[2:]
        check(len(groups) == len(choices))
        pairs = dict(zip(self.settings[:8:2],self.settings[1:8:2]))
        for choice,group in zip(choices,groups):
            check(" | col " in group and " | turn " in group)
            lines = group.splitlines()
            old,new = map(json.loads, lines[1].split(" -> "))
            excerpts = [json.loads(line.strip()) for line in lines if line.startswith('  "')]
            check(len(excerpts) in (1,2) and all(old in s for s in excerpts))
            if choice == "keep":
                check(" TERM " in group and old == new == term)
                check(all("series" in s or "级数" in s for s in excerpts))
            else:
                check(pairs[old] == new and " TERM " not in group)
        return choices
