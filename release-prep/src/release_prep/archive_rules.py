"""Selected nested-text and ZIP layout checks."""
import html, json, re, struct, unicodedata
from urllib.parse import unquote

MAX_DEPTH = 12
SURROGATE = re.compile(r"[\ud800-\udfff]")
UNICODE_ESCAPE = re.compile(r"\\u([a-fA-F0-9]{4})")
DOS = frozenset(
    {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"}
    | {k + str(i) for k in ("COM", "LPT") for i in range(10)}
    | {k + i for k in ("COM", "LPT") for i in ("\u00b9", "\u00b2", "\u00b3")}
)


class Block(Exception):
    pass


def unique(items):
    out = {}
    for key, value in items:
        if key in out:
            raise ValueError()
        out[key] = value
    return out


def loads(body, strict=True):
    if strict:

        def invalid(_):
            raise ValueError()

        return json.loads(body, object_pairs_hook=unique, parse_constant=invalid)
    return json.loads(body)


def sort_key(s):
    return unicodedata.normalize("NFKC", s).casefold()


def path_parts(name):
    parts = name.split("/")
    for p in parts:
        norm = sort_key(p)
        if (
            not p
            or p in {".", ".."}
            or not norm
            or norm in {".", ".."}
            or p.endswith((".", " "))
            or norm.endswith((".", " "))
            or any(x in p or x in norm for x in '<>:"\\|?*')
            or any(ord(x) < 32 or ord(x) == 127 for x in p)
            or "/" in norm
            or p.split(".", 1)[0].upper() in DOS
            or norm.split(".", 1)[0].upper() in DOS
        ):
            raise Block()
    return parts


def verify_local_layout(f, z, items):
    """Verify local metadata and leave no unreviewed gaps between members."""
    offsets = sorted(((i.header_offset, i) for i in items), key=lambda pair: pair[0])
    if not offsets or offsets[0][0] != 0:
        raise Block()
    for n, (offset, i) in enumerate(offsets):
        following = offsets[n + 1][0] if n + 1 < len(offsets) else z.start_dir
        if not 0 <= offset < following:
            raise Block()
        f.seek(offset)
        header = f.read(30)
        if len(header) != 30 or header[:4] != b"PK\x03\x04":
            raise Block()
        _, _, flags, method, _, _, crc, packed, unpacked, nlen, elen = struct.unpack(
            "<4s5H3I2H", header
        )
        if flags != i.flag_bits or method != i.compress_type:
            raise Block()
        local_name = f.read(nlen)
        local_extra = f.read(elen)
        coding = "utf-8" if flags & 0x800 else "cp437"
        if local_name.decode(coding) != i.orig_filename or local_extra:
            raise Block()
        payload_end = f.tell() + i.compress_size
        if payload_end > following:
            raise Block()
        tail = following - payload_end
        if flags & 8:
            if tail not in {12, 16, 20, 24}:
                raise Block()
            f.seek(payload_end)
            descriptor = f.read(tail)
            if tail in {16, 24}:
                if descriptor[:4] != b"PK\x07\x08":
                    raise Block()
                descriptor = descriptor[4:]
            fmt = "<III" if len(descriptor) == 12 else "<IQQ"
            if struct.unpack(fmt, descriptor) != (i.CRC, i.compress_size, i.file_size):
                raise Block()
        elif (
            tail
            or crc != i.CRC
            or packed not in {i.compress_size, 0xFFFFFFFF}
            or unpacked not in {i.file_size, 0xFFFFFFFF}
        ):
            raise Block()
    # The central directory and optional ZIP64 trailer are parsed by zipfile.
    # Explicitly reject trailing bytes outside the declared archive comment.
    f.seek(-22 - len(z.comment), 2)
    footer = f.read(22)
    if (
        len(footer) != 22
        or footer[:4] != b"PK\x05\x06"
        or struct.unpack("<H", footer[-2:])[0] != len(z.comment)
        or f.read() != z.comment
    ):
        raise Block()


def strings(value):
    pending = [(value, 0)]
    while pending:
        node, depth = pending.pop()
        if depth > 256:
            raise Block()
        if isinstance(node, str):
            yield node
        elif isinstance(node, list):
            pending.extend((item, depth + 1) for item in node)
        elif isinstance(node, dict):
            pending.extend((item, depth + 1) for item in node.keys())
            pending.extend((item, depth + 1) for item in node.values())


def variants(value, *, javascript=False):
    pending = [(value, 0)]
    seen = set()
    while pending:
        s, depth = pending.pop()
        if s in seen:
            continue
        seen.add(s)
        if depth > MAX_DEPTH or len(seen) > 10000:
            raise Block()
        if SURROGATE.search(s):
            raise Block()
        yield s
        if "&" in s:
            pending.append((html.unescape(s), depth + 1))
        if "%" in s:
            # A malformed octet must not suppress valid escapes elsewhere.
            # This is an extra detection view only. The original is still scanned
            # and the input bytes must still pass the strict UTF-8 reader.
            pending.append((unquote(s, errors="replace"), depth + 1))
        if "\\u" in s:
            cooked = UNICODE_ESCAPE.sub(lambda m: chr(int(m.group(1), 16)), s)
            if cooked != s:
                cooked = cooked.encode("utf-16", "surrogatepass").decode(
                    "utf-16", "surrogatepass" if javascript else "strict"
                )
                if javascript:
                    # Literal UTF-16 range endpoints in an ECMAScript regex are not scalars.
                    # Keep the raw spelling in that view and still scan adjacent escapes.
                    cooked = SURROGATE.sub(lambda m: chr(92) + "u%04X" % ord(m[0]), cooked)
                pending.append((cooked, depth + 1))
        t = s.strip()
        if t.startswith(("{", "[", '"')) and t.endswith(("}", "]", '"')):
            try:
                nested = loads(t, strict=False)
            except (ValueError, RecursionError):
                pass  # May be an ordinary prose fragment, not a declared JSON file.
            else:
                for field in strings(nested):
                    pending.append((field, depth + 1))
