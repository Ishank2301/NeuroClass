"""Export only four validated label totals for the public explorer."""
import csv
from pathlib import Path
import sqlite3
from contextlib import closing

ROOT = Path(__file__).resolve().parent
LABELS = ("Glioma", "Meningioma", "No Tumor", "Pituitary")


def totals(stream):
    rows = csv.reader(stream, skipinitialspace=True)
    if next(rows, []) != ["filename", *LABELS]:
        raise ValueError("Unexpected label schema on line 1")
    counts = dict.fromkeys(LABELS, 0)
    seen = set()
    for line, row in enumerate(rows, 2):
        key = row[0].strip() if row else ""
        if not key or key in seen:
            raise ValueError(f"Missing or duplicate key on line {line}")
        seen.add(key)
        flags = row[1:]
        if len(flags) != len(LABELS) or set(flags) - {"0", "1"} or flags.count("1") != 1:
            raise ValueError(f"Invalid label encoding on line {line}")
        counts[LABELS[flags.index("1")]] += 1
    if min(counts.values()) < 10:
        raise ValueError("Insufficient aggregate support")
    return counts


def build():
    source = ROOT.parent / "dataset" / "valid" / "_classes.csv"
    with source.open(encoding="utf-8-sig", newline="") as stream:
        counts = totals(stream)
    target = ROOT / "labels.sqlite"
    temp = target.with_suffix(".new.sqlite")
    if temp.exists():
        raise FileExistsError(temp)
    with closing(sqlite3.connect(temp)) as db, db:
        db.execute("CREATE TABLE labels (label TEXT PRIMARY KEY, quantity INTEGER CHECK(quantity>=10))")
        db.executemany("INSERT INTO labels VALUES (?,?)", counts.items())
    temp.replace(target)
    print(len(counts), "labels,", sum(counts.values()), "validation rows")


if __name__ == "__main__":
    build()
