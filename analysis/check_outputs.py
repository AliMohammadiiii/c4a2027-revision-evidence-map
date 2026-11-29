"""Compare a fresh run (outputs/) with the authors' run (expected_outputs/).

Exit status 0 if numbers.json and every CSV table are identical; prints differences otherwise.
Figures are not compared byte-for-byte (PDF metadata differs across matplotlib builds).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
new, exp = ROOT / "outputs", ROOT / "expected_outputs"
problems = 0
a = json.loads((new / "numbers.json").read_text())
b = json.loads((exp / "numbers.json").read_text())
for k in sorted(set(a) | set(b)):
    if a.get(k) != b.get(k):
        problems += 1
        print(f"numbers.json: {k}: got {a.get(k)!r}, expected {b.get(k)!r}")
for f in sorted((exp / "tables").glob("*.csv")):
    g = new / "tables" / f.name
    if not g.exists() or g.read_text() != f.read_text():
        problems += 1
        print(f"table differs or missing: {f.name}")
for f in sorted((exp / "latex").glob("*.tex")):
    g = new / "latex" / f.name
    if not g.exists() or g.read_text() != f.read_text():
        problems += 1
        print(f"latex differs or missing: {f.name}")
print("OK: outputs match expected_outputs" if not problems else f"{problems} differences")
sys.exit(1 if problems else 0)
