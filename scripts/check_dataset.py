from pathlib import Path
from collections import Counter

DATA = Path(__file__).resolve().parents[1] / "data"
for name in ["u.data", "u.item"]:
    p = DATA / name
    print(f"{name}: {'FOUND' if p.exists() else 'MISSING'}")
if (DATA / "u.data").exists():
    rows = sum(1 for _ in open(DATA / "u.data", encoding="latin-1"))
    print(f"rating rows: {rows:,} (MovieLens 100K should contain 100,000)")
if (DATA / "u.item").exists():
    rows = sum(1 for _ in open(DATA / "u.item", encoding="latin-1"))
    print(f"movie rows: {rows:,} (MovieLens 100K should contain 1,682)")
