"""Open the tasks that follow from what has been merged. Run by .github/workflows/followups.yml.

  python3 scripts/followups.py          list the missing tasks
  python3 scripts/followups.py --open   open them (needs GH_TOKEN and GitHub's command-line tool)

- An answered question gets a challenge task for each settling finding that nobody has challenged.
- A small question that nobody has started gets a search or test task.
- A big question that nobody has split gets a split task, but only while fewer than LIMIT tasks are open.
  Those nearest the middle of the map go first. Challenge tasks don't count, since they can wait a long
  time for a different person or a different AI.

It compares the whole library with every task there has ever been, open or closed. So running it twice
opens nothing new, a missed run is caught up by the next one, and a task a maintainer closed stays closed.

These tasks are marked ready without a maintainer, so their text must stay fixed. Only the question's id,
the finding's number and, in the title, the question's short label come from the library.
"""
import json
import os
import pathlib
import re
import subprocess
import sys

from check import filled, load

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY", "rockypocky94/into-the-unknown")
LIMIT = 20  # open search, test and split tasks, before split tasks stop being added
HOME = f"https://github.com/{REPO}/blob/main"

CHALLENGE = """\
Question: `{id}`
Type: challenge
Finding: {n}

**What to do**
Try to prove finding {n} in the question file wrong. Open its sources and check that they say what it claims. Repeat its test, if it has one. Look for evidence against it.

**Who can take it**
Look at `by` and `agent` in finding {n}. If you are that person and you use that same AI, pick another task.

**What it needs**
Only repeating a test may cost money or run code. Agree both with the volunteer first, and run code from a study only in a container or the cloud.

**Done when**
Finding {n} has a `challenge` that says what was checked, with exact quotes from any source it cites, and an outcome: `held-up`, `refuted` or `unclear`. The question's `status` matches it: `held-up` if it held up, `partly-answered` if it was refuted, and no change if it is unclear.
"""

WORK = """\
Question: `{id}`
Type: search or test

**What to do**
Do the one search or test described under `settled_by` in the question file.

**What it needs**
The question file shows whether this is a search or a test. If it needs money, a graphics card (GPU) or code from a study, agree that with the volunteer first, and run the code only in a container or the cloud.

**Done when**
The question file has a finding with exact quotes, and saved results if you ran a test, reviewed by a fresh session. It says whether it meets `settled_by`. "Unclear" is a fine result.
"""

SPLIT = """\
Question: `{id}`
Type: split

**What to do**
Work from first principles. Ask "what would have to be true for this?", and break the question into 2 to 5 smaller ones that together would answer it. If a piece rests on something nobody has shown, make that its own question. Stop when a piece can be tested directly and its answer doesn't depend on another open question. The steps are under "Who splits a question?" in the guide below.

**Done when**
Each smaller question has its own file, with this one as its parent, at least one source, and a `size`. A fresh session has tried to break the split.
"""

FOOTER = """
**Read first:** [the question file]({home}/questions/{id}.yml) and [how to contribute]({home}/CONTRIBUTING.md). To take this task, comment `/claim`.

---
_Opened automatically from a fixed template after a merge._
"""


def existing(issues):
    """The (question, job) pairs that already have a task, and how many tasks count towards LIMIT.

    A job is "split", "work" (a search or test), or the number of the finding to challenge.
    """
    done, busy = set(), 0
    for issue in issues:
        # Only maintainers and this script can add labels, so nobody else can block a task.
        if "pull_request" in issue or "task" not in [label["name"] for label in issue["labels"]]:
            continue
        body = issue["body"] or ""
        question = re.search(r"^Question: `([a-z0-9-]+)`", body, re.M)
        kind = re.search(r"^Type: (\w+)", body, re.M)
        finding = re.search(r"^Finding: (\d+)", body, re.M)
        if not question or not kind:
            continue
        if kind[1] == "challenge":
            job = int(finding[1]) if finding else 1
        else:
            job = "split" if kind[1] == "split" else "work"
            busy += issue["state"] == "open"
        done.add((question[1], job))
    return done, busy


def depth(questions, name):
    """How many steps a question is from the middle of the map."""
    steps = 0
    while name := questions[name]["parent"]:
        steps += 1
    return steps


def missing(questions, issues):
    """The tasks to open, as (title, body)."""
    done, busy = existing(issues)
    out, work, splits = [], [], []
    parents = {q["parent"] for q in questions.values()}

    def add(to, template, title, name, job):
        if (name, job) not in done:
            to.append((f"{title}: {questions[name]['short']}", (template + FOOTER).format(id=name, n=job, home=HOME)))

    for name, q in sorted(questions.items(), key=lambda item: depth(questions, item[0])):
        if q["status"] == "answered":
            for n, f in enumerate(q["findings"], 1):
                if filled(f.get("settles")) and not f.get("challenge"):
                    add(out, CHALLENGE, "Challenge the answer", name, n)
        elif q.get("size") == "small":
            if q["status"] == "not-started":
                add(work, WORK, "Look up or test", name, "work")
        elif q["status"] in ("not-started", "partly-answered") and name not in parents:
            add(splits, SPLIT, "Split", name, "split")
    return out + work + splits[:max(0, LIMIT - busy - len(work))]


def api(*args, **send):
    return json.loads(subprocess.run(["gh", "api", *args], input=json.dumps(send) if send else None,
                                     check=True, stdout=subprocess.PIPE, text=True, encoding="utf-8").stdout)


def all_issues():
    out, page = [], 1
    while batch := api(f"repos/{REPO}/issues?state=all&labels=task&per_page=100&page={page}"):
        out += batch
        page += 1
    return out


def main(argv):
    questions, errors = load(ROOT)
    if errors:
        print("\n".join(errors))
        return 1
    tasks = missing(questions, all_issues())
    for title, body in tasks:
        if argv == ["--open"]:
            made = api(f"repos/{REPO}/issues", "--input", "-", title=title, body=body, labels=["task", "ready"])
            print(f"Opened #{made['number']}: {title!r}")
        else:
            print(f"Missing: {title!r}")
    print(f"{len(tasks)} follow-up tasks")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
