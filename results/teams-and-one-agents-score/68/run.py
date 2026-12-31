"""Test score lines for choosing one agent or a team. Needs only Python 3.

  python3 results/teams-and-one-agents-score/68/run.py
"""
import csv
import itertools
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LINES = range(0, 101)


def load():
    with open(os.path.join(HERE, "scores.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["one"], r["team"] = float(r["one_agent"]), float(r["team"])
        assert 0 <= r["one"] <= 100 and 0 <= r["team"] <= 100, r
    return rows


def group(rows):
    out = {}
    for r in rows:
        if r["one"] != r["team"]:
            out.setdefault(r["study"], []).append((r["one"], r["team"] > r["one"]))
    return out


def share(cases, line):
    """Share right: a team at or below the line, one agent above it."""
    return sum((one <= line) == won for one, won in cases) / len(cases)


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def best_line(studies):
    scores = {x: mean(share(c, x) for c in studies) for x in LINES}
    top = max(scores.values())
    best = [x for x in LINES if scores[x] > top - 1e-9]
    return best[len(best) // 2]


def report(name, rows, detail=False):
    st = group(rows)
    fitted, lines = {}, []
    for s in st:
        line = best_line([c for t, c in st.items() if t != s])
        lines.append(line)
        fitted[s] = share(st[s], line)
    res = {
        "45": mean(share(c, 45) for c in st.values()),
        "fitted": mean(fitted.values()),
        "team": mean(share(c, 1000) for c in st.values()),
        "one": mean(share(c, -1) for c in st.values()),
    }
    n = sum(map(len, st.values()))
    print(f"{name}: {len(st)} studies, {n} cases | 45% line {res['45']:.1%} | "
          f"fitted line {res['fitted']:.1%} (lines {min(lines)} to {max(lines)}) | "
          f"always team {res['team']:.1%} | always one agent {res['one']:.1%}")
    if detail:
        print("\nPer study: cases, right with the 45% line, right with the fitted line, team wins")
        for (s, c), line in zip(st.items(), lines):
            print(f"  {s:20} {len(c):3} {share(c, 45):6.0%} {fitted[s]:6.0%} (line {line}) {share(c, 1000):6.0%}")
        allc = [x for c in st.values() for x in c]
        low = [w for o, w in allc if o <= 45]
        high = [w for o, w in allc if o > 45]
        print(f"\nAll cases: at or below 45 the team won {sum(low)} of {len(low)}; "
              f"above 45 one agent won {len(high) - sum(high)} of {len(high)}.")
        print("Best any single line can do on all studies at once: "
              f"{max(mean(share(c, x) for c in st.values()) for x in LINES):.1%}\n")
    return res


rows = load()
ties = sum(r["one"] == r["team"] for r in rows)
print(f"{len(rows)} rows, {ties} ties left out\n")
report("Main count", rows, detail=True)
print("Side checks")
report("Studies that don't put a team forward as their own system", [r for r in rows if r["own_team"] == "no"])
report("Studies that do", [r for r in rows if r["own_team"] == "yes"])
report("Gaps over 2 points", [r for r in rows if abs(r["one"] - r["team"]) > 2])
report("Only shares of jobs solved", [r for r in rows if r["score_type"] == "solved"])
report("Without TeamBench (shares authors with the 45% study)", [r for r in rows if r["study"] != "TeamBench"])
both = {s for s, c in group(rows).items() if any(o <= 45 for o, _ in c) and any(o > 45 for o, _ in c)}
report("Only studies with scores on both sides of 45", [r for r in rows if r["study"] in both])
big = {s for s, c in group(rows).items() if len(c) >= 4}
report("Only studies with four or more cases", [r for r in rows if r["study"] in big])
print("\nBy kind of work")
for w in sorted({r["work"] for r in rows}):
    st = group([r for r in rows if r["work"] == w])
    print(f"  {w:22} {len(st):2} studies | 45% line {mean(share(c, 45) for c in st.values()):.0%} | "
          f"always team {mean(share(c, 1000) for c in st.values()):.0%}")


print("\nHow much the result depends on which studies were found")
names = list(group(rows))
for k in (1, 2):
    out = []
    for gone in itertools.combinations(names, k):
        st = [c for s, c in group([r for r in rows if r["study"] not in gone]).items()]
        fit = mean(share(c, best_line(st[:i] + st[i + 1:])) for i, c in enumerate(st))
        out.append((mean(share(c, 45) for c in st), fit,
                    mean(share(c, 1000) for c in st), mean(share(c, -1) for c in st)))
    line, fit = [o[0] for o in out], [o[1] for o in out]
    ok = [sum(o[j] >= 0.75 and o[j] > max(o[2:]) for o in out) for j in (0, 1)]
    print(f"  Leaving out {k}: {len(out)} ways | 45% line {min(line):.1%} to {max(line):.1%}, passes in {ok[0]} | "
          f"fitted line {min(fit):.1%} to {max(fit):.1%}, passes in {ok[1]}")
