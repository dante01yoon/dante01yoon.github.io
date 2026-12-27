import csv
from pathlib import Path
from statistics import median

here = Path(__file__).parent
rows = list(csv.DictReader(open(here / "rewriting.csv")))
for model in ("qwen3.5-4b", "gemma4-12b"):
    for group in ("ai", "polished"):
        g = [r for r in rows if r["model"] == model and r["group"] == group]
        before, after = (sum(int(r[k]) for r in g) for k in ("passed_before", "passed_after"))
        print(f"{model} {group}: {before} -> {after} of {len(g)} pass, {sum(int(r['unchanged']) for r in g)} unchanged")
        for d in ("vanguard", "desklib", "roberta"):
            b, a = ([float(r[f"{d}_{k}"]) for r in g] for k in ("before", "after"))
            print(f"  {d}: flagged {sum(x >= 35 for x in b)} -> {sum(x >= 35 for x in a)}, median {median(b):.1f} -> {median(a):.1f}")

reading = list(csv.DictReader(open(here / "reading.csv")))
for model in ("qwen3.5-4b", "gemma4-12b"):
    for reader in ("author", "fresh"):
        g = [r for r in reading if r["model"] == model and r["reader"] == reader and r["unchanged"] == "0"]
        print(f"{model} read by {reader}: meaning changed in {sum(int(r['meaning_changed']) for r in g)} of {len(g)}")
