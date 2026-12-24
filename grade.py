"""Mark a results file against the rules in tasks/tasks.json.

Usage: python grade.py results.json   (or results/v1.json)
"""
import json
import re
import sys


def numbers_in(text):
    """All numbers in the text, with thousands commas removed."""
    return [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", text.replace(",", ""))]


def is_number(s):
    return re.fullmatch(r"-?\d+(?:\.\d+)?", s.replace(",", "")) is not None


def has(answer, item):
    """True if any alternative in 'a|b' appears. Numbers must match as numbers, not as digits inside other numbers."""
    for alt in item.split("|"):
        if is_number(alt):
            if any(abs(n - float(alt.replace(",", ""))) < 1e-9 for n in numbers_in(answer)):
                return True
        elif alt.lower() in answer.lower():
            return True
    return False


def grade(task, answer):
    if answer.startswith(("STOPPED", "CRASH")):
        return False
    g = task["grade"]
    kind = g["type"]
    if kind == "number":
        return any(abs(n - float(task["answer"])) <= g["tol"] for n in numbers_in(answer))
    if kind in ("all_of", "abstain"):
        return all(has(answer, item) for item in g["items"])
    if kind == "all_of_none_of":
        return all(has(answer, i) for i in g["items"]) and not any(has(answer, i) for i in g["none"])
    raise ValueError("unknown grade type: " + kind)


if __name__ == "__main__":
    tasks = {t["id"]: t for t in json.load(open("tasks/tasks.json", encoding="utf-8"))}
    results = json.load(open(sys.argv[1], encoding="utf-8"))
    score, by_group = 0, {}
    for r in results:
        ok = grade(tasks[r["id"]], r["answer"])
        score += ok
        g = by_group.setdefault(r["group"], [0, 0])
        g[0] += ok
        g[1] += 1
        print(f"{'PASS' if ok else 'fail'}  {r['id']:6} {r['answer'][:70]!r}")
    print()
    for name, (p, n) in by_group.items():
        print(f"{name:18} {p}/{n}")
    print(f"TOTAL              {score}/{len(results)}")
