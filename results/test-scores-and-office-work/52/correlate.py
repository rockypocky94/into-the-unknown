"""Rank agreement between people's judgements and test scores, from scores.csv.

designers: human_a is the Elo from arXiv 2611.32321v1, Table 2.
workers: human_a and human_b are the intercept and slope printed in the pictures of
  Figure A.5, arXiv 2604.01363v3 (read by eye). The human score is the share of
  answers rated good enough on a task of the study's median length, 2.75 hours:
  logistic(a + b * log10(minutes)). That log10 minutes is the unit was inferred by
  matching the drawn lines; the paper's own equation uses log10 of duration.
95% range: Bonett-Wright interval for Spearman's rank correlation.
"""
import csv, math, pathlib

rows = list(csv.DictReader(open(pathlib.Path(__file__).parent / "scores.csv")))

def ranks(v):
    return [sum(y < x for y in v) + (sum(y == x for y in v) + 1) / 2 for x in v]

def rho(x, y):
    a, b = ranks(x), ranks(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    return num / math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))

def human(r, minutes=2.75 * 60):
    if r["study"] == "designers":
        return float(r["human_a"])
    z = float(r["human_a"]) + float(r["human_b"]) * math.log10(minutes)
    return 1 / (1 + math.exp(-z))

for study, test in (("designers", "HLE"), ("workers", "HLE"), ("workers", "MMLU-Pro")):
    use = [r for r in rows if r["study"] == study and r["test"] == test and r["test_score"]]
    x, y = [human(r) for r in use], [float(r["test_score"]) for r in use]
    n, r = len(use), rho(x, y)
    half = 1.96 * math.sqrt((1 + r * r / 2) / (n - 3))
    lo, hi = math.tanh(math.atanh(r) - half), math.tanh(math.atanh(r) + half)
    loo = [rho(x[:i] + x[i+1:], y[:i] + y[i+1:]) for i in range(n)]
    print(f"{study} vs {test}: n={n} rho={r:.2f} 95% range {lo:.2f} to {hi:.2f}; "
          f"leaving out one model at a time: {min(loo):.2f} to {max(loo):.2f}")
    if study == "workers":
        for h in (0.5, 25):
            print(f"  at {h} hours: rho={rho([human(q, h * 60) for q in use], y):.2f}")
        for q, h in sorted(zip(use, x), key=lambda t: -t[1]):
            print(f"  {q['model']}: {h:.1%} good enough, {test} {q['test_score']}")
