import csv
from math import comb, sqrt
from pathlib import Path
from statistics import median

here = Path(__file__).parent


def read(name):
    with open(here / name, newline="") as f:
        return list(csv.DictReader(f))


def interval(hits, n):
    """95% Wilson interval, in percent."""
    p, z = hits / n, 1.96
    mid, half = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return " to ".join(f"{100 * (mid + s * half) / (1 + z * z / n):.0f}%" for s in (-1, 1))


# Cutoffs that flag about 2% of human texts, from slop-zero's eval/results/english-detectors.csv
EQUAL = {"vanguard": 35, "desklib": 94.5, "roberta": 98.61}

rows = read("rewriting.csv")
for model in ("qwen3.5-4b", "gemma4-12b"):
    for group in ("ai", "polished"):
        g = [r for r in rows if r["model"] == model and r["group"] == group]
        before, after = (sum(int(r[k]) for r in g) for k in ("passed_before", "passed_after"))
        print(f"{model} {group}: {before} ({interval(before, len(g))}) -> {after} ({interval(after, len(g))}) "
              f"of {len(g)} pass")
        kept = sum(r["unchanged"] == "1" and r["passed_after"] == "0" for r in g)
        print(f"  {sum(r['passed_after'] == '0' for r in g)} fail, {kept} of them returned unchanged")
        for d in ("vanguard", "desklib", "roberta"):
            b, a = ([float(r[f"{d}_{k}"]) for r in g] for k in ("before", "after"))
            print(f"  {d}: flagged {sum(x >= 35 for x in b)} -> {sum(x >= 35 for x in a)}, median {median(b):.1f} -> {median(a):.1f}, "
                  f"equally strict {sum(x >= EQUAL[d] for x in b)} -> {sum(x >= EQUAL[d] for x in a)}")

small, large = ({r["id"]: r["passed_after"] for r in rows if r["model"] == m and r["group"] == "polished"} for m in ("qwen3.5-4b", "gemma4-12b"))
print(f"polished essays passing only with 4B {sum(small[i] > large[i] for i in small)}, only with 12B {sum(small[i] < large[i] for i in small)}")

attempts = read("attempts.csv")
tries = [r for r in attempts if r["attempt"] != "0"]
print(f"\nextra 4B run: {len({r['id'] for r in tries})} essays rewritten in {len(tries)} attempts")
for d in ("vanguard", "desklib", "roberta"):
    print(f"  {d} below 35% on {sum(float(r[d]) < 35 for r in tries)}")
original = {r["id"]: r for r in attempts if r["attempt"] == "0"}
accepted = [r for r in tries if float(r["vanguard"]) < 35]
print("  vanguard below 35%, by attempt:", {n: f"{sum(r['attempt'] == n for r in accepted)} of {sum(r['attempt'] == n for r in tries)}" for n in "123"})
for d in ("vanguard", "desklib", "roberta"):
    change = [float(r[f"{d}_logit"]) - float(original[r["id"]][f"{d}_logit"]) for r in accepted]
    print(f"  {d} raw score on those attempts: median change {median(change):+.1f}, fell on {sum(c < 0 for c in change)} of {len(change)}")
opening = [r for r in tries if r["attempt"] == "1"]
print("  flagged after one attempt, equally strict:", {d: f"{sum(float(r[d]) >= EQUAL[d] for r in opening)} of {len(opening)}" for d in EQUAL})
first = {r["id"]: r["passed_after"] for r in rows if r["model"] == "qwen3.5-4b" and r["group"] == "polished"}
again = {r["id"]: r["essay_passed"] for r in attempts}
assert first.keys() == again.keys()
print(f"  passed: {sum(v == '1' for v in first.values())} in the main run, {sum(v == '1' for v in again.values())} in the extra run")
print(f"  only main {sum(first[i] > again[i] for i in first)}, only extra {sum(first[i] < again[i] for i in first)}\n")

reading = read("reading.csv")
for model in ("qwen3.5-4b", "gemma4-12b"):
    for reader in ("author", "fresh"):
        g = [r for r in reading if r["model"] == model and r["reader"] == reader and r["unchanged"] == "0"]
        print(f"{model} read by {reader}: meaning changed in {sum(int(r['meaning_changed']) for r in g)} of {len(g)}")
