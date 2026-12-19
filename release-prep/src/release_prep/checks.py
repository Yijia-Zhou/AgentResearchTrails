"""Bounded local checks and receipt fingerprints."""
import hashlib
import json
import stat


class Stop(Exception):
    def __init__(self, *reasons):
        self.reasons = reasons
        super().__init__(*reasons)


def require(ok, *reasons):
    if not ok:
        raise Stop(*reasons)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "DUPLICATE_KEY")
        result[key] = value
    return result


def bad_number(_):
    raise Stop("BAD_JSON")


def parse(text):
    try:
        return json.loads(text, object_pairs_hook=unique, parse_constant=bad_number)
    except (UnicodeError, ValueError, RecursionError):
        raise Stop("BAD_JSON") from None


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(table):
    return digest(json.dumps(table, sort_keys=True, separators=(",", ":")).encode())


def ordinary(path, folder=False):
    info = path.lstat()
    return not getattr(info, "st_file_attributes", 0) & 1024 and (
        stat.S_ISDIR if folder else stat.S_ISREG
    )(info.st_mode)
