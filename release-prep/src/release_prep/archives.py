"""Deterministic stored archives for this exercise."""
import io
import stat
import zipfile
from . import archive_rules as s5
from .checks import Stop, require

MAX_COUNT = 8
MAX_BYTES = 1024 ** 2


def pack(root, table, comment=b"", notes=None):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_STORED, allowZip64=False) as z:
        for key in sorted(table):
            info = zipfile.ZipInfo(root + "/" + key)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.comment = (notes or {}).get(key, b"")
            z.writestr(info, table[key])
        z.comment = comment
    return buf.getvalue()


def unpack(blob, root):
    # No extraction. Stored payloads have a bounded input size and no hidden deflate tail.
    require(22 <= len(blob) <= MAX_BYTES, "ZIP_LAYOUT")
    fp = io.BytesIO(blob)
    table = {}
    notes = {}
    seen = set()
    prefixes = {}
    try:
        with zipfile.ZipFile(fp) as z:
            items = z.infolist()
            require(0 < len(items) <= MAX_COUNT, "ZIP_LAYOUT")
            for info in items:
                name = info.orig_filename
                parts = s5.path_parts(name)
                require(
                    info.filename == name
                    and parts[0] == root
                    and len(parts) > 1
                    and not info.extra
                    and info.flag_bits in (0, 2048)
                    and info.compress_type == zipfile.ZIP_STORED
                    and info.file_size == info.compress_size
                    and stat.S_ISREG(info.external_attr >> 16)
                    and not info.external_attr & 1024,
                    "ZIP_LAYOUT",
                )
                # Directory entries are not written. Check all implicit ancestor collisions.
                for j in range(1, len(parts) + 1):
                    token = "/".join(parts[:j])
                    key = s5.sort_key(token)
                    signature = (token, j == len(parts))
                    require(prefixes.setdefault(key, signature) == signature, "ZIP_LAYOUT")
                require(key not in seen, "ZIP_LAYOUT")
                seen.add(key)
            s5.verify_local_layout(fp, z, items)
            for info in items:
                rel = info.filename[len(root) + 1 :]
                with z.open(info) as f:
                    data = f.read(info.file_size + 1)
                require(len(data) == info.file_size, "ZIP_LAYOUT")
                table[rel] = data
                notes[rel] = info.comment
            comment = z.comment
        # Reconstruct both headers, central directory and footer including comments.
        require(pack(root, table, comment, notes) == blob, "ZIP_LAYOUT")
        return table, comment, notes
    except Stop:
        raise
    except Exception:
        raise Stop("ZIP_LAYOUT") from None
