"""Marker-only synthetic coverage. Count affected physical rows or member names once."""
import json
import re
from .checks import Stop, require, parse
from .scope import document

ESC = re.compile(r"\\u([0-9a-fA-F]{4})")

# Inline media are outside this text-only profile. Never decode or render them.
_INLINE = re.compile(r"data:(?:(?:image|video|audio)/|application/octet-stream|[^\s,]*;base64,)", re.I)
# A finite set starting a math message is not a serialized JSON object.
_SET = re.compile(r"\{\s*[+-]?[0-9]+(?:\s*,\s*[+-]?[0-9]+)*\s*\}(?=\s|$)")


class Probe:
    def __init__(self, deny):
        self.deny = [s.casefold() for s in deny]
        self.hit = False

    def string(self, s):
        for _ in range(12):
            folded = s.casefold()
            if any(word in folded for word in self.deny):
                self.hit = True
                return
            decoded = ESC.sub(lambda m: chr(int(m[1], 16)), s)
            if decoded == s:
                return
            s = decoded
        raise Stop("LIMIT")

    def walk(self, node, depth=0, field=None):
        require(depth <= 64, "LIMIT")
        if isinstance(node, dict):
            for key, value in node.items():
                self.string(key)
                key.encode("utf8")
                self.walk(value, depth + 1, key)
        elif isinstance(node, list):
            for item in node:
                self.walk(item, depth + 1)
        elif isinstance(node, str):
            self.string(node)
            node.encode("utf-8")
            require(not _INLINE.search(node), "UNSUPPORTED_CONTENT")
            t = node.strip()
            # The entire text has already been checked for literal and escaped markers.
            if field in ("text", "message", "last_agent_message") and _SET.match(t):
                return
            if (
                t.startswith("{")
                or t.startswith('["')
                or t.startswith("[{")
                or (t.startswith(("[", '"')) and t.endswith(("]", '"')))
            ):
                try:
                    nested = parse(t)
                except Stop:
                    if re.fullmatch(r"\[[a-zA-Z0-9 _-]+\]", t):
                        return
                    raise
                self.walk(nested, depth + 1)
        else:
            self.string(json.dumps(node, allow_nan=False))

    def record(self, b):
        self.string(b.decode("utf8"))
        obj = document(b)
        require(type(obj) is dict, "RECORD")
        self.walk(obj)
        return obj


def scan(snapshot, expected, deny):
    issues = set(snapshot.issues)
    names = snapshot.names
    if names != set(expected):
        issues.add("MEMBER_SET")
    hits = lines = 0
    scanned = set()
    for name in sorted(names):
        p = Probe(deny)
        p.string(name)
        hits += int(p.hit)
        if name not in snapshot.data:
            continue
        raw = snapshot.data[name]
        ok = raw.endswith(b"\n") and b"\r" not in raw
        if not ok:
            issues.add("LINE_FORMAT")
        for line in raw.removesuffix(b"\n").split(b"\n"):
            p = Probe(deny)
            try:
                require(0 < len(line) <= 262144, "LIMIT")
                p.record(line)
                lines += 1
            except Stop as exc:
                issues.update(exc.reasons)
                ok = False
            except (ValueError, RecursionError, OverflowError):
                issues.add("ENCODING")
                ok = False
            hits += int(p.hit)
        if ok:
            scanned.add(name)
    if hits:
        issues.add("RESIDUAL")
    unknown = len((names | set(expected)) - scanned)
    coverage = dict(
        expected_members=len(expected),
        scanned_members=len(scanned),
        physical_lines=lines or None,
        uncovered=unknown,
        residuals=hits if hits or not unknown else None,
    )
    return issues, coverage


def overlay(data, rows, deny, approved):
    from .native import overlay as check_target

    probe = Probe(deny)
    obj = probe.record(data)
    require(not probe.hit, "RESIDUAL")
    check_target(obj, rows, approved)
