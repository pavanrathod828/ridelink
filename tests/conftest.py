import sys
from pathlib import Path

# Make `app` and `tests.helpers` importable when running plain `pytest` from the repo root.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
