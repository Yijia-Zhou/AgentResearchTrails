"""Selected ReleasePrep token cursor and relative-alias checks, adapted for the demo."""
import json
import re

from .checks import require

MAX_DEPTH = 64
MAX_STRING = 4096
SAFE_PART = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}\Z")
PROTECTED_ALIASES = {
    "aux",
    "nul",
    "prn",
    "con",
    "conin$",
    "conout$",
    *(x + str(i) for x in ("com", "lpt") for i in range(10)),
}


def alias(value):
    require(isinstance(value, str) and len(value) <= MAX_STRING, "INVALID_ALIAS")
    if value == ".":
        return value
    parts = value.split("/")
    require(
        all(
            SAFE_PART.fullmatch(p)
            and not p.endswith(".")
            and p.split(".", 1)[0].casefold() not in PROTECTED_ALIASES
            for p in parts
        ),
        "INVALID_ALIAS",
    )
    return value


def token_check(ok):
    require(ok, "TOKEN_LAYOUT")


LEX = re.compile(r'[ \t\r\n]+|"(?:[^"\\]|\\.)*"|[{}\[\]:,]|[^ \t\r\n{}\[\]:,"]+')


def write_spans(text, targets):
    """Locate only selected value tokens using a lexical cursor and syntax stack."""
    stream = (m for m in LEX.finditer(text) if m[0][0] not in " \t\r\n")
    found = {}

    def take():
        current = next(stream, None)
        token_check(current is not None)
        return current

    def visit(first, path, depth):
        token_check(depth <= MAX_DEPTH)
        if path in targets:
            token_check(first[0].startswith('"'))
            found[path] = (first.start(), first.end())
        if first[0] == "{":
            token = take()
            while token[0] != "}":
                token_check(token[0].startswith('"'))
                k = json.loads(token[0])
                token_check(take()[0] == ":")
                visit(take(), path + (k,), depth + 1)
                delim = take()
                if delim[0] == "}":
                    break
                token_check(delim[0] == ",")
                token = take()
        elif first[0] == "[":
            token = take()
            idx = 0
            while token[0] != "]":
                visit(token, path + (idx,), depth + 1)
                delim = take()
                if delim[0] == "]":
                    break
                token_check(delim[0] == ",")
                token = take()
                idx += 1

    visit(take(), (), 0)
    token_check(next(stream, None) is None and set(found) == set(targets))
    return found
