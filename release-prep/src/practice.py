"""Synthetic log review. No data paths in argv. Standard output is always a v4 receipt."""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from release_prep.checks import require
from workshop.catalog import area
from workshop.contract import ACTIONS, safe, encode
from workshop.desk import interact
from workshop.delivery import deliver


def run(action, slot):
    home = area(slot)
    lock = home / "private/busy"
    try:
        lock.mkdir()
    except FileExistsError:
        require(False, "BUSY")
    try:
        if action in ("build","check"):
            return deliver(home, action)
        require(not os.path.lexists(home / "review-copy")
                and not os.path.lexists(home / "private/witness.json"), "OUTPUT_EXISTS")
        return interact(home, action)
    finally:
        lock.rmdir()


def main(args):
    action = args[0] if len(args) == 2 and args[0] in ACTIONS else "invalid"
    def execute():
        require(action != "invalid", "BAD_ARGUMENTS")
        return run(action, args[1])
    code, result = safe(action, execute)
    sys.stdout.buffer.write(encode(result))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
