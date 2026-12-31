"""How closely do doctors' marks follow test scores? Rank correlation (Spearman) and 95% range.

Run from the project folder: python3 results/test-scores-and-medical-work/51/run.py
Needs only Python. It reads the three tables next to it and prints results.txt.

Main range: Bonett and Wright's formula for a rank correlation.
Checks: redrawing models at random, and (EHRNoteQA) redrawing whole base-model families,
because many of its models are versions of the same base model.
Rule, set before running: "strong" means 0.7 or more. A range that takes in both 0 and 0.7 is unclear.
"""
import csv
import math
import pathlib
import random

HERE = pathlib.Path(__file__).parent
STRONG = 0.7


def load(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ranks(v):
    return [sum(b < a for b in v) + (sum(b == a for b in v) + 1) / 2 for a in v]


def rho(x, y):
    a, b = ranks(x), ranks(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    sab = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    saa, sbb = sum((p - ma) ** 2 for p in a), sum((q - mb) ** 2 for q in b)
    return sab / math.sqrt(saa * sbb) if saa and sbb else None


def formula(r, n):
    half = 1.96 * math.sqrt((1 + r * r / 2) / (n - 3))
    return math.tanh(math.atanh(r) - half), math.tanh(math.atanh(r) + half)


def middle95(draws):
    d = sorted(x for x in draws if x is not None)
    return d[int(0.025 * len(d))], d[int(0.975 * len(d)) - 1]


def redraw(x, y, groups=None, times=10000):
    rng = random.Random(51)
    groups = groups or list(range(len(x)))
    names = sorted(set(groups))
    out = []
    for _ in range(times):
        pick = [i for g in rng.choices(names, k=len(names)) for i in range(len(x)) if groups[i] == g]
        if len({x[i] for i in pick}) > 2:
            out.append(rho([x[i] for i in pick], [y[i] for i in pick]))
    return middle95(out)


def verdict(lo, hi):
    if lo <= 0 and hi >= STRONG:
        return "unclear"
    return "a link" if lo > 0 else "no strong link"


def report(label, rows, doctors, test, groups=None):
    rows = [r for r in rows if r[test] and r[doctors]]
    x, y = [float(r[doctors]) for r in rows], [float(r[test]) for r in rows]
    r = rho(x, y)
    lo, hi = formula(r, len(x))
    a, b = redraw(x, y)
    line = f"{label}: models {len(x)}, match {r:.2f}, 95% range {lo:.2f} to {hi:.2f} ({verdict(lo, hi)}); redrawing models {a:.2f} to {b:.2f}"
    if groups:
        a, b = redraw(x, y, [q[groups] for q in rows])
        line += f"; redrawing families {a:.2f} to {b:.2f}"
    print(line)


ehr = load("ehrnoteqa.csv")
for r in ehr:
    r["doctors"] = sum(float(r[k]) for k in ("doctor_a", "doctor_b", "doctor_c")) / 3
print("EHRNoteQA study, 19 older models, average of three doctors")
for t in ("mmlu", "medqa"):
    report(f"  {t}", ehr, "doctors", t, "base_model")
print("  Each doctor alone (should repeat the paper's Table 5)")
for d in ("doctor_a", "doctor_b", "doctor_c"):
    print("   ", d, *(f"{t} {rho([float(r[d]) for r in ehr], [float(r[t]) for r in ehr]):.3f}" for t in ("mmlu", "medqa")))

arena = load("medarena.csv")
print("MedArena study, 10 ranked models")
for t in ("mmlu", "medqa"):
    report(f"  {t}", arena, "doctor_rating", t)
print("  Checks")
report("  mmlu, makers' own figures first", [{**r, "mmlu": r["mmlu_maker"] or r["mmlu"]} for r in arena], "doctor_rating", "mmlu")
for t in ("mmlu", "medqa"):
    report(f"  {t}, without gemini-flash-1.5 (few votes)", [r for r in arena if r["model"] != "gemini-flash-1.5"], "doctor_rating", t)
rng = random.Random(51)
for t in ("mmlu", "medqa"):
    rows = [r for r in arena if r[t]]
    out = []
    for _ in range(10000):
        x = []
        for r in rows:
            m, lo, hi = (float(r[k]) for k in ("doctor_rating", "rating_low", "rating_high"))
            z = rng.gauss(0, 1)
            x.append(m + z * ((hi - m) if z > 0 else (m - lo)) / 1.96)
        out.append(rho(x, [float(r[t]) for r in rows]))
    print("  {}, same models, doctors' votes redrawn: {:.2f} to {:.2f}".format(t, *middle95(out)))

gp = load("gpbench.csv")
print("GPBench study, 10 models")
for t in ("mmlu", "medqa"):
    report(f"  {t}", gp, "doctor_score", t)
print("  Check")
report("  medqa, all 10 models, two scores from other papers",
       [{**r, "medqa": r["medqa"] or r["medqa_other"]} for r in gp], "doctor_score", "medqa")
