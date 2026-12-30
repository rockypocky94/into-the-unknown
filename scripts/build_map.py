"""Build the map website into _site/ from the question files and git history."""
import json
import os
import pathlib
import shutil
import subprocess
import sys

import yaml

from check import load

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout


def history():
    """Each accepted change, oldest first: the status of every question it touched."""
    steps = []
    log = git("log", "--first-parent", "--reverse", "--format=%H %cI", "--", "questions")
    for line in log.splitlines():
        sha, when = line.split()
        changed = {}
        # -m --first-parent also lists the files that a merge commit brought in
        names = git("show", "-m", "--first-parent", "--root", "--format=", "--name-only", "--diff-filter=AM",
                    sha, "--", "questions")
        for name in names.splitlines():
            try:
                q = yaml.safe_load(git("show", f"{sha}:{name}"))
                changed[pathlib.Path(name).stem] = q["status"]
            except (yaml.YAMLError, KeyError, TypeError):
                continue
        if changed:
            steps.append({"date": when, "status": changed})
    return steps


def main():
    questions, errors = load(ROOT)
    if errors:
        print("\n".join(errors))
        return 1
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "site", OUT)
    data = {"repo": os.environ.get("GITHUB_REPOSITORY", "rockypocky94/into-the-unknown"),
            "questions": list(questions.values()), "history": history()}
    (OUT / "map.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Built the map: {len(questions)} questions, {len(data['history'])} steps of history")
    return 0


if __name__ == "__main__":
    sys.exit(main())
