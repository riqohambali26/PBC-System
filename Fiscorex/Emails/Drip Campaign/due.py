"""Print the drip steps due on a date (default: today, UTC) and not yet in "done".

Usage: python3 -I due.py [YYYY-MM-DD]      Output: group step_index day due_date
"""
import datetime as D
import json
import sys


def due(state, today):
    done = {(d["group"], d["day"]) for d in state["done"]}
    for g, start in state["starts"].items():
        for i, day in enumerate(state["step_days"], 1):
            when = D.date.fromisoformat(start) + D.timedelta(day - 1)
            if when <= today and (int(g), day) not in done:
                yield int(g), i, day, when


if __name__ == "__main__":
    state = json.load(open("drip-state.json"))
    # Self-check: group 1 starts 2026-10-31, so its day 3 is due 2026-11-02.
    assert (1, 2, 3, D.date(2026, 11, 2)) in due({**state, "done": []}, D.date(2026, 11, 2))
    today = D.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else D.datetime.now(D.timezone.utc).date()
    for row in sorted(due(state, today), key=lambda r: (r[3], r[0])):
        print(*row)
