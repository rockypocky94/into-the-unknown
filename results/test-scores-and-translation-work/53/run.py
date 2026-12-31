"""Compare contest rankings by people with rankings by test score. Needs only Python 3.

  python3 results/test-scores-and-translation-work/53/run.py
"""
import csv
import math
import pathlib
import random

HERE = pathlib.Path(__file__).parent
DRAWS = 10000


def ranks(v):
    return [sum(x < y for x in v) + (sum(x == y for x in v) + 1) / 2 for y in v]


def spearman(a, b):
    a, b = ranks(a), ranks(b)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    top = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    low = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return top / low if low else None


def fisher(r, n):
    z, w = math.atanh(r), 1.96 / math.sqrt(n - 3)
    return math.tanh(z - w), math.tanh(z + w)


def bootstrap(a, b):
    rng, out = random.Random(53), []
    while len(out) < DRAWS:
        pick = [rng.randrange(len(a)) for _ in a]
        r = spearman([a[i] for i in pick], [b[i] for i in pick])
        if r is not None:
            out.append(r)
    out.sort()
    return out[int(0.025 * DRAWS)], out[int(0.975 * DRAWS) - 1]


human = {}
for row in csv.DictReader((HERE / "human.csv").open(encoding="utf-8")):
    human.setdefault(row["pair"], {})[row["model"]] = float(row["human"])
table = {r["model"]: r for r in csv.DictReader((HERE / "scores.csv").open(encoding="utf-8"))}


def compare(name, column):
    score = {m: float(r[column]) for m, r in table.items() if r[column]}
    print(f"\n{name}")
    for pair, people in human.items():
        used = [m for m in people if m in score]
        line = f"  {pair:27} {len(used)} of {len(people):2} models  "
        if len(used) < 4:
            print(line + "too few to compare")
            continue
        a, b = [people[m] for m in used], [score[m] for m in used]
        r = spearman(a, b)
        line += f"rank correlation {r:+.2f}  "
        if abs(r) > 0.9999:
            print(line + "95% range can't be calculated from a perfect match of so few models")
        else:
            f, d = fisher(r, len(used)), bootstrap(a, b)
            print(line + f"95% range: Fisher {f[0]:+.2f} to {f[1]:+.2f}, resampling {d[0]:+.2f} to {d[1]:+.2f}")


compare("General test: English part of MMLU-ProX", "mmlu_prox_english")
compare("Test of many languages: MMLU-ProX average of 29 languages", "mmlu_prox_average")
print("\nNo usable score: " + ", ".join(m for m, r in table.items() if not r["mmlu_prox_average"]))
