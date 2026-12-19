"""Explicit synthetic authority and bounded, non-following tree reads."""
import os
import re
import stat
import unicodedata
from dataclasses import dataclass
from .checks import Stop, require, parse, digest, ordinary
from .tokens import alias

LIMIT = 1024 * 1024
INDEX = "session_index.jsonl"


def safe_name(s):
    require(
        type(s) is str
        and re.fullmatch("[a-z][a-z0-9-]{0,39}", s)
        and not re.fullmatch("con|prn|nul|aux|com[0-9]|lpt[0-9]", s),
        "BAD_ARGUMENTS",
    )
    return s


def location(name):
    require(isinstance(name, str) and len(name) < 200, "UNSAFE_PATH")
    try:
        require(alias(name) != ".", "UNSAFE_PATH")
    except Stop:
        raise Stop("UNSAFE_PATH") from None


def canonical(name):
    return unicodedata.normalize("NFKC", name).casefold()


def directory(path, create=False):
    if create:
        path.mkdir(exist_ok=True)
    require(ordinary(path, True), "UNSAFE_PATH")
    return path


def identity(path):
    st = path.lstat()
    return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)


def read_file(path):
    require(ordinary(path) and path.lstat().st_nlink == 1, "UNSAFE_PATH")
    before = identity(path)
    require(before[2] <= LIMIT, "LIMIT")
    with path.open("rb") as f:
        st = os.fstat(f.fileno())
        require((st.st_dev, st.st_ino) == before[:2], "CHANGED")
        data = f.read(LIMIT + 1)
    require(len(data) == before[2] and before == identity(path), "CHANGED")
    return data, before


@dataclass
class Snapshot:
    data: dict
    ids: dict
    issues: set
    names: set


def snapshot(home):
    data, ids, issues, names = {}, {}, set(), set()
    seen = set()
    budget = 0

    def walk(folder, prefix, depth):
        nonlocal budget
        require(depth <= 8, "LIMIT")
        directory(folder)
        ids[prefix] = identity(folder)
        for p in folder.iterdir():
            require(len(seen) < 256, "LIMIT")
            name = prefix + p.name
            require(canonical(name) not in seen, "COLLISION")
            seen.add(canonical(name))
            if ordinary(p, True):
                location(name)
                require(walk(p, name + "/", depth + 1), "MEMBER_SET")
            else:
                names.add(name)
                try:
                    location(name)
                    require(name.endswith(".jsonl"), "UNKNOWN_MEMBER")
                    require(ordinary(p) and p.lstat().st_nlink == 1, "UNSAFE_PATH")
                    budget += p.lstat().st_size
                    require(budget <= 8 * LIMIT, "LIMIT")
                    data[name], ids[name] = read_file(p)
                except Stop as e:
                    issues.update(e.reasons)
        require(ids[prefix] == identity(folder), "CHANGED")
        return any(n.startswith(prefix) for n in names)

    walk(home, "", 0)
    return Snapshot(data, ids, issues, names)


def document(b):
    try:
        return parse(b.decode("utf8"))
    except (UnicodeError, RecursionError):
        raise Stop("ENCODING") from None


def declarations(sel, policy):
    require(
        isinstance(sel, dict)
        and set(sel)
        == {"case", "source_kind", "path_semantics", "test_only", "sessions", "files"}
        and sel["test_only"] is True
        and sel["source_kind"] == "codex"
        and sel["path_semantics"] == "posix",
        "UNSUPPORTED_SOURCE",
    )
    require(
        isinstance(policy, dict)
        and set(policy)
        == {"case", "test_only", "scope", "literal_rules", "forbid_after", "allowed_edits"}
        and policy["case"] == sel["case"]
        and policy["scope"] == "synthetic"
        and policy["test_only"] is True,
        "POLICY",
    )
    require(
        type(sel["files"]) is list
        and 1 < len(sel["files"]) <= 64
        and type(sel["sessions"]) is list,
        "SELECTION",
    )
    hashes = {}
    for f in sel["files"]:
        require(
            set(f) == {"file", "source_sha256"}
            and re.fullmatch("[0-9a-f]{64}", f["source_sha256"]),
            "SELECTION",
        )
        name = f["file"]
        location(name)
        require(canonical(name) not in {canonical(n) for n in hashes}, "COLLISION")
        hashes[name] = f["source_sha256"]
    require(INDEX in hashes, "SELECTION")
    rules, deny, edits = (policy[k] for k in ("literal_rules", "forbid_after", "allowed_edits"))
    require(
        type(rules) is dict
        and "ROOT" in rules
        and type(deny) is list
        and 0 < len(deny) <= 128
        and type(edits) is list
        and 0 < len(edits) <= 4096,
        "POLICY",
    )

    def literal(v):
        return type(v) is str and v.strip() and len(v) <= 2048 and all(ord(c) >= 32 for c in v)

    require(all(map(literal, deny)), "POLICY")
    for r, d in rules.items():
        require(
            set(d) == {"find", "replace"}
            and all(map(literal, d.values()))
            and d["find"] in deny
            and d["find"] != d["replace"],
            "POLICY",
        )
    for field, prefix in (("find", "/synthetic/"), ("replace", "/release-prep/")):
        path = rules["ROOT"][field]
        require(path.startswith(prefix), "ROOT")
        location(path[len(prefix) :])
    for item in edits:
        require(
            isinstance(item, dict)
            and set(item)
            in (
                {"file", "line", "pointer", "rule"},
                {"file", "line", "pointer", "rule", "decoded_pointer"},
            )
            and item["file"] in hashes
            and type(item["line"]) is int
            and item["line"] > 0
            and item["rule"] in rules,
            "PERMISSION",
        )
    return hashes
