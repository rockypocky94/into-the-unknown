"""Recount the studies in table.csv. Reads only the files in this folder."""
import csv
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
METHODS = ("EWC", "replay", "A-GEM", "L2", "O-LoRA", "GEM", "LwF", "DER++")
WEAK = ("I-LoRA", "CITB", "FOREVER and AIMMerging", "SAPT")  # plain training did badly


def score(text):
    """Turn 'printed 1', 'mean 1 2 3' or 'final 1 change -2 factor 3/4' into a score right after learning."""
    kind, *rest = text.split()
    if kind == "printed":
        return float(rest[0])
    if kind == "mean":
        return sum(map(float, rest)) / len(rest)
    assert kind == "final" and rest[1] == "change" and rest[3] == "factor", text
    return float(rest[0]) - float(rest[2]) * float(Fraction(rest[4]))


rows = list(csv.DictReader(open(HERE / "table.csv", encoding="utf-8", newline="")))
keys = [(r["arxiv"], r["model"], r["setting"], r["method"], r["table"]) for r in rows]
assert len(keys) == len(set(keys)), "the same result is in the table twice"
for r in rows:
    r["none"], r["with"] = score(r["no_protection_from"]), score(r["protected_from"])
    r["before"] = score(r["start"]) if r["start"] else 0.0
    assert abs(r["none"] - float(r["no_protection"])) < 1e-3, r
    assert abs(r["with"] - float(r["protected"])) < 1e-3, r
    assert int(r["updates"]) >= 4, r
    assert r["none"] <= (0.95 if r["none"] <= 1 else 95), r


def ratios(chosen, start=True, average=False):
    """One number per method and study: protected / no protection, over all the study's settings."""
    groups = defaultdict(list)
    for r in chosen:
        off = r["before"] if start else 0.0
        groups[r["method"], r["study"]].append((r["with"] - off, r["none"] - off))
    out = defaultdict(dict)
    for (m, s), g in groups.items():
        out[m][s] = sum(a / b for a, b in g) / len(g) if average else sum(a for a, _ in g) / sum(b for _, b in g)
    return out


def verdict(v):
    n, ok, low = len(v), sum(x >= 0.975 for x in v), sum(x < 0.95 for x in v)
    word = "too few studies" if n < 3 else "costs little" if ok >= 0.75 * n else "costs a lot" if low >= 0.75 * n else "neither"
    return n, ok, low, word


def show(title, res):
    print(f"\n{title}\n{'method':8}{'studies':>8}{'>=97.5%':>9}{'<95%':>6}  result")
    for m in METHODS:
        n, ok, low, word = verdict(list(res[m].values()))
        print(f"{m:8}{n:>8}{ok:>9}{low:>6}  {word}")


used = [r for r in rows if r["counted"] == "yes"]
main = ratios(used)
print(f"{len(rows)} rows, {len(used)} counted, {len({r['study'] for r in used})} studies")
show("MAIN COUNT", main)
print("\nPercent of no protection, study by study")
for s in dict.fromkeys(r["study"] for r in used):
    kinds = {r["score_type"] for r in used if r["study"] == s}
    print(f"  {s} ({', '.join(sorted(kinds))}): " + ", ".join(f"{m} {100 * main[m][s]:.1f}" for m in METHODS if s in main[m]))
print("\nLargest model (billion parameters) for each method, and in studies where it reached 97.5%")
for m in METHODS:
    size = lambda keep: max((float(r["size_billion"]) for r in used if r["method"] == m and keep(r)), default=0)
    print(f"  {m}: {size(lambda r: True):g}, {size(lambda r: main[m][r['study']] >= 0.975):g}")
big = ratios([r for r in used if r["model"] == "Qwen3-14B"])
print("Qwen3-14B alone: " + ", ".join(f"{m} {100 * v:.1f}" for m in METHODS for v in big[m].values()))

show("ONLY SCORES PRINTED IN THE PAPER", ratios([r for r in used if r["score_type"] == "printed"]))
show("WITHOUT TAKING OFF THE SCORE BEFORE LEARNING", ratios(used, start=False))
show("AVERAGING THE PERCENTAGES INSTEAD OF THE SCORES", ratios(used, average=True))
show("WITHOUT FOUR STUDIES WHERE PLAIN TRAINING DID BADLY", ratios([r for r in used if r["study"] not in WEAK]))
show("COUNTING TREELORA'S EWC TOO", ratios(used + [r for r in rows if r["study"] == "TreeLoRA" and r["method"] == "EWC"]))
print("\nLEAVING OUT ANY ONE STUDY")
for m in ("EWC", "replay", "A-GEM"):
    bad = [s for s in main[m] if verdict([x for t, x in main[m].items() if t != s])[3] != "costs little"]
    print(f"  {m}: " + (f"no longer costs little without {', '.join(bad)}" if bad else "still costs little each time"))
