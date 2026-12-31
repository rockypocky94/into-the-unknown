"""Rank correlation between programmers' choices and test scores, with 95% ranges."""
import csv, math, pathlib, random


def ranks(xs):
    return [sum(y < x for y in xs) + (sum(y == x for y in xs) + 1) / 2 for x in xs]


def spearman(a, b):
    a, b = ranks(a), ranks(b)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va, vb = sum((x - ma) ** 2 for x in a), sum((y - mb) ** 2 for y in b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb) if va and vb else None


def formula_range(r, n):  # Fisher z with the Bonett-Wright standard error
    z, w = math.atanh(r), 1.96 * math.sqrt((1 + r * r / 2) / (n - 3))
    return math.tanh(z - w), math.tanh(z + w)


def resampled(d):
    v = sorted(x for x in (spearman(*zip(*rng.choices(d, k=len(d)))) for _ in range(10000)) if x is not None)
    return v[int(.025 * len(v))], v[int(.975 * len(v))]


def show(name, d):
    r = spearman(*zip(*d))
    f, b = formula_range(r, len(d)), resampled(d)
    print(f"{name:42} n={len(d)} r={r:+.2f}  95% range {f[0]:+.2f} to {f[1]:+.2f}"
          f"  | resampling models {b[0]:+.2f} to {b[1]:+.2f}")


rng = random.Random(50)
rows = list(csv.DictReader(open(pathlib.Path(__file__).with_name("scores.csv"), encoding="utf-8")))
PLACES = [1, 1, 2, 3, 3, 3, 4, 4, 9, 9]  # Figure 5, same order as scores.csv
people = [-p for p in PLACES]
show("MMLU-Pro", [(p, float(r["general_test"])) for p, r in zip(people, rows)
                  if r["general_test"] and "?" not in r["general_test"]])
show("MMLU-Pro, with GPT-4o (version not stated)", [(p, float(r["general_test"].rstrip("?")))
                                                    for p, r in zip(people, rows) if r["general_test"]])
show("LiveCodeBench", [(p, -float(r["coding_place"])) for p, r in zip(people, rows) if r["coding_place"]])
print("Correlations printed in the paper, same formula for the range:")
for name, r, n in (("LiveBench", .10, 9), ("BigCodeBench", -.15, 8), ("LiveCodeBench", -.10, 9)):
    f = formula_range(r, n)
    print(f"  {name:14} n={n} r={r:+.2f}  95% range {f[0]:+.2f} to {f[1]:+.2f}")
