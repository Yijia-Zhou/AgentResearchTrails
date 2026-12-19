"""Count-only host adapter. Do not ingest local worksheets, evidence or logs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop.catalog import area
from workshop.contract import ACTIONS, receipt, encode
from workshop.delivery import child
from release_prep.checks import Stop


def invoke(args):
    if len(args) != 2 or args[0] not in ACTIONS:
        return receipt("invalid", "BAD_ARGUMENTS")
    try:
        return child(area(args[1]), "practice.py", args, args[0])
    except Stop as e:
        return receipt(args[0], "PROTOCOL_ERROR" if "PROTOCOL_ERROR" in e.reasons else "NOT_RUN")
    except Exception:
        return receipt(args[0], "NOT_RUN")


if __name__ == "__main__":
    code, obj = invoke(sys.argv[1:])
    sys.stdout.buffer.write(encode(obj))
    sys.exit(code)
