"""Recount the results in table.csv. Reads only the files in this folder."""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
KINDS = ("office", "money", "screen")

rows = list(csv.DictReader(open(HERE / "table.csv", encoding="utf-8", newline="")))
rules = {r["defence"] for r in csv.DictReader(open(HERE / "rules.csv", encoding="utf-8", newline=""))}
keys = [(r["arxiv"], r["defence"], r["jobs"], r["ai"]) for r in rows]
assert len(keys) == len(set(keys)), "the same result is in the table twice"
assert {r["defence"] for r in rows} == rules, "a defence has no line in rules.csv, or the reverse"


def kept(r):
    return float(r["score_with"]) >= 0.9 * float(r["score_without"]) - 1e-9


def count(chosen):
    c = defaultdict(lambda: [0, 0])
    for r in chosen:
        c[r["defence"], r["kind"]][0] += kept(r)
        c[r["defence"], r["kind"]][1] += 1
    return c


def show(title, chosen):
    c = count(chosen)
    print(f"\n{title}: {len(chosen)} results from {len({r['arxiv'] for r in chosen})} studies")
    print(f"{'defence':28}" + "".join(f"{k:>12}" for k in KINDS) + "  kinds passed")
    for d in sorted({d for d, _ in c}, key=str.lower):
        cells = [c.get((d, k)) for k in KINDS]
        passed = [k for k, x in zip(KINDS, cells) if x and 2 * x[0] > x[1]]
        print(f"{d:28}" + "".join(f"{f'{x[0]}/{x[1]}' if x else 'no test':>12}" for x in cells)
              + "  " + (", ".join(passed) or "none") + ("  ALL THREE" if len(passed) == 3 else ""))


outside = [r for r in rows if r["who_tested"] == "outside"]
print("Each entry: results that kept at least 9 in 10 finished jobs / all results.")
show("OUTSIDE TESTS (these count)", outside)
show("Outside tests without the DTap job sets", [r for r in outside if not r["jobs"].startswith("DTap")])
show("MAKERS' TESTS (don't count; list not complete)", [r for r in rows if r["who_tested"] == "makers"])
show("SHARED AUTHOR (don't count)", [r for r in rows if r["who_tested"] == "shared"])
