"""Offline test assembler. Read the pinned archive, expose only its six inbox files."""
import hashlib
import os
import sys
import tempfile
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
from release_prep.checks import require, ordinary
from release_prep.scope import directory, safe_name, location, read_file

PIN = "a3d875c2750366de6c1275c355b6a7740f666e2ed4ed99d0f4664d73eb7d74aa"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unpack(path):
    from io import BytesIO
    data = read_file(path)[0]
    require(len(data) == 17525 and sha(data) == PIN, "INPUT")
    with zipfile.ZipFile(BytesIO(data)) as z:
        require(len(set(z.namelist())) == len(z.infolist()) == 9 and not z.testzip(), "INPUT")
        require(sum(i.file_size for i in z.infolist()) == 15485, "INPUT")
        for n in z.namelist():
            location(n)
            require(n.startswith("p2a-workshop/"), "INPUT")
        parts = {n.split("/",1)[1]: z.read(n) for n in z.namelist()}
        lines = parts.pop("SHA256SUMS.txt").decode().splitlines()
        require(len(lines) == 8 and {s[66:]:s[:64] for s in lines}
                == {k:sha(v) for k,v in parts.items()}, "INPUT")
        inbox = {k[6:]:v for k,v in parts.items() if k.startswith("inbox/")}
        require(len(inbox) == 6 and "session_index.jsonl" in inbox, "INPUT")
        return inbox


def install(inbox, slot, base=PROJECT.parent):
    area = directory(base / "exercises", True)
    dest = area / safe_name(slot)
    require(not os.path.lexists(dest), "EXISTS")
    stage = Path(tempfile.mkdtemp(dir=area))
    (stage / "private").mkdir()
    (stage / "exercise").write_bytes(b"synthetic-codex-v1\n")
    for name, raw in inbox.items():
        location(name)
        p = stage / "inbox" / name
        p.parent.mkdir(exist_ok=True, parents=True)
        with p.open("xb") as f:
            f.write(raw)
    require(not os.path.lexists(dest), "EXISTS")
    stage.rename(dest)
    return dest


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 3, "INPUT")
        install(unpack(Path(sys.argv[1])), sys.argv[2])
        print("INSTALLED_SYNTHETIC")
    except BaseException:
        print("SETUP_BLOCKED")
        raise SystemExit(2)
