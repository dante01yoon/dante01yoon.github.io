"""Run python3 analyze.py beside the two CSVs. Python 3, standard library only."""
import csv
from statistics import median
from pathlib import Path

def read(name):
    with Path(__file__).with_name(name).open() as f:
        return list(csv.DictReader(f))

queue, pairs = read("queue.csv"), read("pairs.csv")
assert len(queue) == 90 and len(pairs) == 60
def mid(rows, group, key):
    values = [float(r[key]) for r in rows if r["group"] == group]
    assert len(values) == 30
    return median(values)

for arm in "ABC":
    waits = [float(r["acquired_ms"]) - float(r["accepted_ms"])
             for r in queue if r["group"] == arm]
    assert len(waits) == 30
    print(arm, "queue median (ms)", round(median(waits), 3))
for key in ["t32_ms", "t128_ms", "t256_ms", "end_ms"]:
    n, d = [mid(pairs, arm, key) for arm in "ND"]
    print(key, "N, D, D minus N", round(n, 3), round(d, 3), round(d-n, 3))
for arm in "ND":
    spans = [float(r["t256_ms"]) - float(r["t32_ms"])
             for r in pairs if r["group"] == arm]
    print(arm, "32 to 256 (ms)", round(median(spans), 3))
