"""Literal permissions in decoded values, exact byte patches on the original wire."""
import json
import re
from collections import defaultdict
from .checks import require, Stop, parse
from .native import permit
from .tokens import write_spans


def group(policy):
    result = defaultdict(list)
    for rule in policy["allowed_edits"]:
        result[rule["file"], rule["line"]].append(rule)
    return result


def pointer(obj, path):
    require(type(path) is str and path.startswith("/"), "PERMISSION")
    steps = []
    try:
        for k in path[1:].split("/"):
            step = int(k) if type(obj) is list and k == "0" else k
            obj = obj[step]
            steps.append(step)
    except (KeyError, IndexError, TypeError):
        raise Stop("PERMISSION") from None
    require(type(obj) is str, "PERMISSION")
    return tuple(steps), obj


def unique(value, rule):
    old = rule["find"]
    start = value.find(old)
    require(start >= 0 and value.find(old, start + 1) < 0, "AMBIGUOUS")
    return start, start + len(old)


def boundaries(text, token):
    # One character in the decoded string can occupy 1, 2, 6 or 12 wire characters.
    start, end = token
    i = start + 1
    offsets = [i]
    while i < end - 1:
        if text[i] != "\\":
            i += 1
        elif text[i + 1] != "u":
            i += 2
        else:
            high = int(text[i + 2 : i + 6], 16)
            i += 6
            if 0xD800 <= high <= 0xDBFF:
                require(
                    text[i : i + 2] == "\\u" and 0xDC00 <= int(text[i + 2 : i + 6], 16) <= 0xDFFF,
                    "ENCODING",
                )
                i += 6
        offsets.append(i)
    return offsets


def fragment(text):
    return json.dumps(text, ensure_ascii=False)[1:-1]


def patch(line, items, rules, name):
    text = line.decode()
    row = parse(text)
    spans = []
    for item in items:
        ptr, inner, key = item["pointer"], item.get("decoded_pointer"), item["rule"]
        permit(name, row, ptr, inner, key)
        path, value = pointer(row, ptr)
        loc = boundaries(text, write_spans(text, {path})[path])
        rule = rules[key]
        replacement = fragment(rule["replace"])
        if inner:
            subpath, leaf = pointer(parse(value), inner)
            sub = boundaries(value, write_spans(value, {subpath})[subpath])
            start, end = unique(leaf, rule)
            start, end = sub[start], sub[end]
            replacement = fragment(replacement)
        else:
            start, end = unique(value, rule)
            require(key == "ROOT" or len(value) > end - start, "PERMISSION")
        a, b = (len(text[: loc[i]].encode()) for i in (start, end))
        spans.append((a, b, replacement.encode()))
    previous = len(line)
    for start, end, buf in sorted(spans, reverse=True):
        require(end <= previous, "OVERLAP")
        line = line[:start] + buf + line[end:]
        previous = start
    return line


def prepare(data, policy):
    by_row = group(policy)
    result = {}
    for n, raw in data.items():
        parts = []
        for i, line in enumerate(raw.splitlines(keepends=True), 1):
            items = by_row.pop((n, i), [])
            parts.append(patch(line, items, policy["literal_rules"], n) if items else line)
        result[n] = b"".join(parts)
    require(not by_row, "PERMISSION")
    return result


# Independent lexer for verification. Neither the writer nor its locations are used.
QUOTED = re.compile(r'"(?:[^"\\]|\\.)*"')
UNIT = re.compile(
    r'\\u[dD][89aAbB][0-9a-fA-F]{2}\\u[dD][c-fC-F][0-9a-fA-F]{2}|\\u[0-9A-Fa-f]{4}|\\.|[^"\\]'
)


def wire_values(text):
    matches = iter(QUOTED.finditer(text))

    def take(value):
        m = next(matches, None)
        require(m and parse(m[0]) == value, "FIDELITY")
        return m

    def visit(obj, path):
        if isinstance(obj, dict):
            for k, v in obj.items():
                take(k)
                yield from visit(v, path + (k,))
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                yield from visit(v, path + (i,))
        elif isinstance(obj, str):
            token = take(obj)
            offsets = [token.start() + 1]
            offsets.extend(
                m.end() for m in UNIT.finditer(text, token.start() + 1, token.end() - 1)
            )
            require(len(offsets) == len(obj) + 1 and offsets[-1] == token.end() - 1, "FIDELITY")
            yield path, (obj, offsets)

    result = dict(visit(parse(text), ()))
    require(next(matches, None) is None, "FIDELITY")
    return result


def compare_line(left, right, name, items, rules):
    if not items:
        require(left == right, "FIDELITY")
        return
    before = left.decode()
    after = right.decode()
    row = parse(before)
    positions = wire_values(before)
    intervals = []
    for item in items:
        ptr, inner, key = item["pointer"], item.get("decoded_pointer"), item["rule"]
        permit(name, row, ptr, inner, key)
        path = tuple(0 if x == "0" else x for x in ptr[1:].split("/"))
        require(path in positions, "PERMISSION")
        text, offsets = positions[path]
        rule = rules[key]
        replacement = json.encoder.encode_basestring(rule["replace"])[1:-1]
        if inner:
            inside = wire_values(text)
            sub = (inner[1:],)
            require(sub in inside, "PERMISSION")
            text, inner_map = inside[sub]
            offsets = [offsets[j] for j in inner_map]
            replacement = json.encoder.encode_basestring(replacement)[1:-1]
        hits = list(re.finditer("(?=" + re.escape(rule["find"]) + ")", text))
        require(len(hits) == 1, "AMBIGUOUS")
        start = hits[0].start()
        require(key == "ROOT" or len(text) > len(rule["find"]), "PERMISSION")
        intervals.append((offsets[start], offsets[start + len(rule["find"])], replacement))
    a = b = 0
    for start, end, value in sorted(intervals):
        require(start >= a, "OVERLAP")
        require(before[a:start] == after[b : b + start - a], "FIDELITY")
        b += start - a
        require(after[b : b + len(value)] == value, "FIDELITY")
        b += len(value)
        a = end
    require(before[a:] == after[b:], "FIDELITY")


def compare(source, candidate, policy):
    require(source.keys() == candidate.keys(), "MEMBER_SET")
    remaining = group(policy)
    count = 0
    for n, raw in source.items():
        left, right = raw.splitlines(keepends=True), candidate[n].splitlines(keepends=True)
        require(len(left) == len(right), "FIDELITY")
        for i, (a, b) in enumerate(zip(left, right), 1):
            items = remaining.pop((n, i), [])
            compare_line(a, b, n, items, policy["literal_rules"])
            count += len(items)
    require(not remaining, "PERMISSION")
    return count
