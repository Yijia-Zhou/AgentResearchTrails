"""Internal child process, deliberately separate from the authoring command."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workshop.catalog import area
from workshop.contract import safe, encode
from workshop.delivery import stage_check

if __name__ == "__main__":
    code, obj = safe("check", lambda: stage_check(area(sys.argv[1]), sys.argv[2]))
    sys.stdout.buffer.write(encode(obj))
    sys.exit(code)
