"""Narrow, read-only discovery of a named synthetic inbox. No body during discovery."""
import os
import sys
import re
from datetime import datetime, timezone
from pathlib import Path

from release_prep import native, scope, rescan
from release_prep.checks import require, ordinary, digest, fingerprint
from release_prep.scope import INDEX, read_file, directory, identity

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent / "exercises"


def version():
    files = [PROJECT / "practice.py", PROJECT / "practice_host.py"]
    for package in ("release_prep", "workshop"):
        files.extend(sorted((PROJECT / package).glob("*.py")))
    parts = {p.relative_to(PROJECT).as_posix(): digest(read_file(p)[0]) for p in files}
    return fingerprint([tuple(sys.version_info), parts])


def area(slot):
    home = directory(directory(ROOT) / scope.safe_name(slot))
    require(read_file(home / "exercise")[0] == b"synthetic-codex-v1\n", "UNSUPPORTED")
    directory(home / "inbox")
    directory(home / "private")
    return home


def utc(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(value.endswith("Z") and dt.utcoffset() == timezone.utc.utcoffset(dt), "RECORD")
    return dt


def first(path):
    # Buffered readline can read the rest of a short file. Request one byte at a time.
    require(ordinary(path) and path.lstat().st_nlink == 1, "UNSAFE_PATH")
    stamp = identity(path)
    line = bytearray()
    with path.open("rb", buffering=0) as stream:
        info = os.fstat(stream.fileno())
        require((info.st_dev, info.st_ino) == stamp[:2], "CHANGED")
        while len(line) < 65536:
            piece = stream.read(1)
            require(piece, "RECORD")
            line.extend(piece)
            if piece == b"\n":
                break
    require(stamp == identity(path) and line.endswith(b"\n"), "CHANGED")
    return bytes(line)


def names(folder, prefix="", depth=0):
    directory(folder)
    require(depth <= 8, "LIMIT")
    stamp = identity(folder)
    entries = []
    for path in folder.iterdir():
        name = prefix + path.name
        scope.location(name)
        if ordinary(path, True):
            entries.extend(names(path, name + "/", depth + 1))
        else:
            require(ordinary(path) and path.lstat().st_nlink == 1, "UNSAFE_PATH")
            entries.append(name)
        require(len(entries) <= 64, "LIMIT")
    require(entries and stamp == identity(folder), "CHANGED")
    return entries


class Catalog:
    def __init__(self, home):
        self.home = home
        self.folder = home / "inbox"
        paths = sorted(names(self.folder))
        require(INDEX in paths and len(set(map(scope.canonical, paths))) == len(paths), "INDEX")
        index = read_file(self.folder / INDEX)[0]
        self.lines = index.splitlines(keepends=True)
        rows = list(native.wire_rows(index))
        native.text_subset({INDEX: rows})
        self.order = [row["id"] for row in rows]
        require(len(rows) == len(paths) - 1 == len(set(self.order)) and rows, "INDEX")
        self.items = {}
        self.titles = {}
        self.times = {}
        self.roots = {}
        heads = {INDEX: digest(index)}
        for name in paths:
            if name == INDEX:
                continue
            require(name.startswith("sessions/") and name.endswith(".jsonl"), "GRAPH")
            raw = first(self.folder / name)
            heads[name] = digest(raw)
            r, = native.wire_rows(raw)
            require(r["type"] == "session_meta" and type(r["ordinal"]) is int
                    and r["ordinal"] == 0, "GRAPH")
            native.text_subset({INDEX: [], name: [r]})
            p = r["payload"]
            sid = p["id"]
            require(sid in self.order and sid not in self.items, "GRAPH")
            title = rows[self.order.index(sid)]["thread_name"]
            require(title.strip() and len(title) <= 256, "INDEX")
            utc(r["timestamp"])
            self.times[sid], self.titles[sid], self.roots[sid] = r["timestamp"], title, p["cwd"]
            if p["source"] == "cli":
                require("parent_thread_id" not in p and "thread_source" not in p, "GRAPH")
                parent = None
            else:
                parent = p["parent_thread_id"]
                spawn = p["source"]["subagent"]["thread_spawn"]
                require(parent and parent == spawn["parent_thread_id"]
                        and p["thread_source"] == "subagent", "GRAPH")
            self.items[sid] = dict(id=sid, file=name, parent_id=parent)
        native.graph(dict(sessions=list(self.items.values()), files=[dict(file=n) for n in paths]))
        self.parents = [x for x in self.order if self.items[x]["parent_id"] is None]
        require(all(x in self.parents or self.items[x]["parent_id"] in self.parents
                    for x in self.order), "UNSUPPORTED")
        self.heads = heads
        self.token = fingerprint([home.name, heads, version()])

    def branch(self, root):
        require(root in self.parents, "GRAPH")
        return [root] + [x for x in self.order if self.items[x]["parent_id"] == root]

    def select(self, choice):
        if choice in self.parents:
            return choice
        if re.fullmatch(r"#[1-9][0-9]?", choice):
            i = int(choice[1:])
            require(i <= len(self.parents), "NO_MATCH")
            return self.parents[i-1]
        matches = [x for x in self.parents if self.titles[x] == choice]
        require(matches, "NO_MATCH")
        require(len(matches) == 1, "AMBIGUOUS_TITLE")
        return matches[0]

    def freeze(self, root):
        # Only reachable after explicit branch confirmation, or rechecking that selection.
        ids = self.branch(root)
        positions = [i for i, sid in enumerate(self.order) if sid in ids]
        data = {INDEX: b"".join(self.lines[i] for i in positions)}
        for sid in ids:
            name = self.items[sid]["file"]
            data[name] = read_file(self.folder / name)[0]
            require(digest(data[name].partition(b"\n")[0]+b"\n") == self.heads[name], "CHANGED")
        require(sum(map(len, data.values())) <= 8 * scope.LIMIT, "LIMIT")
        selection = dict(case=self.home.name, source_kind="codex", path_semantics="posix",
                         test_only=True, sessions=[self.items[x] for x in ids],
                         files=[dict(file=k, source_sha256=digest(v)) for k,v in data.items()])
        manifest = dict(available=len(self.order), catalog=self.token, root=root, selection=selection,
                        index_map=[[i+1,j+1,self.order[i]] for j,i in enumerate(positions)])
        rows = native.view(data)
        native.topology(selection, rows, self.roots[root])
        for path, group in rows.items():
            if path != INDEX:
                times = [utc(row["timestamp"]) for row in group]
                require(times == sorted(times), "RECORD")
            for row in group:
                rescan.Probe([]).walk(row)
        require(Catalog(self.home).token == self.token, "CHANGED")
        return manifest, data, rows
