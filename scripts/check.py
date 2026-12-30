"""Check the library. Usage: python3 scripts/check.py [folder] [--base folder]

With --base, also compares against the accepted version, so that IDs stay
permanent and changes to rules or scripts are pointed out to the reviewer.
"""
import datetime as dt
import pathlib
import re
import sys

import yaml

STATUS = {"not-started", "partly-answered", "answered", "held-up", "dead-end"}
EVIDENCE = {"none", "partial", "good"}
FIT = {"low", "some", "high"}
SIZE = {"big", "small"}
FINDING = {"date", "by", "agent", "claim", "notes", "settles", "results", "rerun", "sources", "review", "challenge"}
VERDICT = {"supported", "not-supported", "unclear"}
OUTCOME = {"held-up", "refuted", "unclear"}
REQUIRED = ["id", "question", "short", "area", "parent", "added", "status",
            "evidence", "swarm_fit", "known", "sources", "findings", "ruled_out"]
TEXT = ["question", "short", "area", "known", "missing", "why_unknown", "settled_by"]
OPTIONAL = {"missing", "why_unknown", "settled_by", "size"}
RESULT_TYPES = {".md", ".txt", ".csv", ".json", ".py"}
MAX_RESULT = 200_000
ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def filled(v):
    return isinstance(v, str) and v.strip() != ""


def is_date(v):
    try:
        dt.date.fromisoformat(v)
        return True
    except (TypeError, ValueError):
        return False


def check_sources(items, where, err, quotes=False):
    if not isinstance(items, list):
        return err(f"{where} must be a list")
    for s in items:
        if not (isinstance(s, dict) and filled(s.get("title")) and filled(s.get("url"))):
            err(f"each entry in {where} needs a title and a url")
        elif not re.fullmatch(r"https://[^\s\"'<>]+", s["url"]):
            err(f"{where}: {s['url']!r} is not an https link")
        elif quotes and not (filled(s.get("quote")) and 20 <= len(s["quote"].strip()) <= 400):
            err(f"{where}: {s['url']} needs a quote of 20 to 400 characters, copied exactly from the source")


def check_question(q, stem, err):
    if not isinstance(q, dict):
        return err("the file must be a list of fields")
    for k in REQUIRED:
        if k not in q:
            err(f"missing field: {k}")
    for k in set(q) - set(REQUIRED) - OPTIONAL:
        err(f"unknown field: {k}")
    if q.get("id") != stem or not ID.fullmatch(stem):
        err("id must match the file name, in lowercase words joined by hyphens")
    for k in TEXT:
        if k in q and k != "known" and not filled(q[k]):
            err(f"{k} must be text")
    if filled(q.get("short")) and len(q["short"]) > 60:
        err("short must be 60 characters or fewer")
    if not is_date(q.get("added")):
        err('added must be a quoted date like "2026-12-30"')
    for k, allowed in (("status", STATUS), ("evidence", EVIDENCE), ("swarm_fit", FIT)):
        if not isinstance(q.get(k), str) or q[k] not in allowed:
            err(f"{k} must be one of: {', '.join(sorted(allowed))}")
    if "size" in q and (not isinstance(q["size"], str) or q["size"] not in SIZE):
        err("size must be big or small; leave it out if nobody has judged it, which counts as big")
    if q.get("size") == "small" and not filled(q.get("settled_by")):
        err("a small question needs settled_by: the one search or test that would settle it")
    check_sources(q.get("sources"), "sources", err)

    findings = q.get("findings")
    if not isinstance(findings, list):
        return err("findings must be a list")
    settled = held = False
    for i, f in enumerate(findings, 1):
        w = f"finding {i}"
        if not isinstance(f, dict):
            err(f"{w} must be a set of fields")
            continue
        for k in sorted(set(f) - FINDING, key=str):
            err(f"{w} has an unknown field: {k}")
        for k in ("notes", "settles"):
            if k in f and not filled(f[k]):
                err(f"{w}: {k} must be text")
        if filled(f.get("settles")):
            settled = True
        for k in ("by", "agent", "claim"):
            if not filled(f.get(k)):
                err(f"{w} needs {k}")
        if not is_date(f.get("date")):
            err(f"{w} needs a date in quotation marks")
        check_sources(f.get("sources", []), f"{w} sources", err, quotes=True)
        if not f.get("sources") and not filled(f.get("results")):
            err(f"{w} needs sources, or a results folder")
        if filled(f.get("results")) and not filled(f.get("rerun")):
            err(f"{w} has results, so it needs rerun: one command that repeats the test")
        r = f.get("review")
        if not isinstance(r, dict):
            err(f"{w} needs a review by a fresh session")
        else:
            if not isinstance(r.get("verdict"), str) or r["verdict"] not in VERDICT:
                err(f"{w}: review verdict must be one of: {', '.join(sorted(VERDICT))}")
            if r.get("session") not in ("separate", "subagent"):
                err(f"{w}: review session must be separate or subagent")
            for k in ("agent", "notes"):
                if not filled(r.get(k)):
                    err(f"{w}: review needs {k}")
            if filled(f.get("settles")) and r.get("verdict") != "supported":
                err(f"{w} can't settle the question unless its review says supported")
        c = f.get("challenge")
        if c is not None:
            if not isinstance(c, dict):
                err(f"{w}: challenge must be a set of fields")
                continue
            for k in ("by", "agent", "notes"):
                if not filled(c.get(k)):
                    err(f"{w}: challenge needs {k}")
            if not is_date(c.get("date")):
                err(f"{w}: challenge needs a date in quotation marks")
            check_sources(c.get("sources", []), f"{w} challenge sources", err, quotes=True)
            if not isinstance(c.get("outcome"), str) or c["outcome"] not in OUTCOME:
                err(f"{w}: challenge outcome must be one of: {', '.join(sorted(OUTCOME))}")
            if (c.get("by"), c.get("agent")) == (f.get("by"), f.get("agent")):
                err(f"{w}: the challenger must be a different person or a different AI")
            elif c.get("outcome") == "held-up" and filled(f.get("settles")):
                held = True
    ruled = q.get("ruled_out")
    if not isinstance(ruled, list):
        err("ruled_out must be a list")
    else:
        for r in ruled:
            if not (isinstance(r, dict) and filled(r.get("idea")) and filled(r.get("reason"))):
                err("each ruled_out entry needs an idea and a reason")
    if q.get("status") in ("answered", "held-up") and not (filled(q.get("known")) and q.get("sources")):
        err("an answered question needs known and sources")
    if q.get("status") == "not-started" and findings:
        err("a question with findings can't be not-started; use partly-answered or answered")
    if q.get("status") == "partly-answered" and not findings:
        err("partly-answered needs a finding")
    if q.get("status") == "answered" and not settled:
        err("answered needs a finding that says in settles how it meets settled_by; otherwise use partly-answered")
    if q.get("status") == "held-up" and not held:
        err("held-up needs a finding with settles, whose challenge outcome is held-up")
    if q.get("status") == "dead-end" and not ruled:
        err("dead-end needs a ruled_out entry that says why")


def load(root):
    """Return ({id: question}, [problems])."""
    out, errors = {}, []
    for p in sorted((root / "questions").iterdir()):
        def err(msg, name=p.name):
            errors.append(f"questions/{name}: {msg}")
        if p.is_symlink() or not p.is_file() or p.suffix != ".yml":
            err("only .yml files belong here")
            continue
        try:
            q = yaml.safe_load(p.read_text(encoding="utf-8"))
        except (yaml.YAMLError, UnicodeDecodeError, ValueError) as e:
            err(f"could not be read: {e}")
            continue
        check_question(q, p.stem, err)
        if isinstance(q, dict):
            out[p.stem] = q
    roots = [i for i, q in out.items() if q.get("parent") is None]
    if len(roots) != 1:
        errors.append(f"exactly one question may have no parent, found {len(roots)}")
    parents = {q["parent"] for q in out.values() if isinstance(q.get("parent"), str)}
    for i, q in out.items():
        if i in parents and q.get("size") == "small":
            errors.append(f"questions/{i}.yml: it has smaller questions below it, so it can't be small")
        elif i not in parents and q.get("size") != "small" and isinstance(q.get("findings"), list) and any(
                isinstance(f, dict) and filled(f.get("settles")) for f in q["findings"]):
            errors.append(f"questions/{i}.yml: split it first; only a small question can be settled by a finding")
        seen, cur = {i}, q.get("parent")
        while cur is not None:
            if not isinstance(cur, str) or cur not in out:
                errors.append(f"questions/{i}.yml: parent {cur!r} does not exist")
                break
            if cur in seen:
                errors.append(f"questions/{i}.yml: parents go round in a circle")
                break
            seen.add(cur)
            cur = out[cur].get("parent")
    return out, errors


def files(root):
    return {p.relative_to(root).as_posix(): p for p in root.rglob("*")
            if ".git" not in p.relative_to(root).parts and (p.is_symlink() or p.is_file())}


def content(p):
    return ("link", str(p.readlink())) if p.is_symlink() else ("file", p.read_bytes())


def main(argv):
    base = None
    if "--base" in argv:
        i = argv.index("--base")
        base = pathlib.Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    root = pathlib.Path(argv[0] if argv else ".")
    questions, errors = load(root)
    for name, p in files(root).items():
        if name.startswith("results/"):
            if p.is_symlink():
                errors.append(f"{name}: links are not allowed in results")
            elif p.suffix not in RESULT_TYPES or p.stat().st_size > MAX_RESULT:
                errors.append(f"{name}: results must be {', '.join(sorted(RESULT_TYPES))} files under 200 KB")
    if base:
        old = {p.stem for p in (base / "questions").glob("*.yml")}
        for i in sorted(old - set(questions)):
            errors.append(f"questions/{i}.yml: IDs are permanent, so this file can't be removed or renamed")
        a, b = files(base), files(root)
        for name in sorted(set(a) | set(b)):
            if name.startswith(("questions/", "results/")):
                continue
            if name not in a or name not in b or content(a[name]) != content(b[name]):
                print(f"REVIEW BY HAND: {name!r} changes the rules, scripts or website")
    for e in errors:
        # repr keeps odd characters in a submission from being read as log commands
        print("PROBLEM:", repr(e)[1:-1])
    print(f"{len(questions)} questions, {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
