"""Show how much of a Claude plan is used, so an agent can stop at a limit you set.

Claude Code gives these numbers only to its status line, not to the agent. So this script does two jobs:

  python3 scripts/usage.py --save    the status line command: reads Claude Code's data and saves the numbers
  python3 scripts/usage.py           what the agent runs: prints the saved numbers

It saves only the two percentages, when they reset, and the time, in a file on this computer. It sends nothing.
"""
import json
import pathlib
import sys
import time

FILE = pathlib.Path.home() / ".cache" / "into-the-unknown" / "usage.json"
WINDOWS = {"five_hour": "5-hour limit", "seven_day": "weekly limit"}
STALE = 15 * 60  # seconds


def save():
    limits = json.load(sys.stdin).get("rate_limits") or {}
    found = {k: {f: limits[k].get(f) for f in ("used_percentage", "resets_at")}
             for k in WINDOWS if (limits.get(k) or {}).get("used_percentage") is not None}
    if found:
        FILE.parent.mkdir(parents=True, exist_ok=True)
        FILE.write_text(json.dumps({"saved_at": time.time(), "limits": found}))
    print(" · ".join(f"{WINDOWS[k]} {v['used_percentage']:.0f}% used" for k, v in found.items()))
    return 0


def show():
    try:
        data = json.loads(FILE.read_text())
    except (OSError, ValueError):
        print("UNKNOWN: no usage saved on this computer")
        return 1
    age = time.time() - data["saved_at"]
    if age > STALE:
        print(f"UNKNOWN: the last numbers are {age / 60:.0f} minutes old")
        return 1
    for k, v in data["limits"].items():
        if v.get("resets_at") and v["resets_at"] < time.time():
            print(f"{WINDOWS[k]}: UNKNOWN, it has reset since the last numbers")
        else:
            print(f"{WINDOWS[k]}: {v['used_percentage']:.0f}% used")
    return 0


if __name__ == "__main__":
    sys.exit(save() if sys.argv[1:] == ["--save"] else show())
