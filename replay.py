"""Replay a saved run step by step.

Usage:
  python replay.py runs/<run>.jsonl          summary of every task
  python replay.py runs/<run>.jsonl nm3      every step of one task
"""
import json
import sys
from collections import Counter

events = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
start = events[0]
print(f"Run {start.get('run_id')}  model {start.get('model')}  max steps {start.get('max_steps')}")
steps = events[1:]

if len(sys.argv) > 2:
    task = sys.argv[2]
    for e in (e for e in steps if e.get("task") == task):
        kind = e["event"]
        if kind == "model":
            print(f"\nstep {e['step']}  model  {e['seconds']}s  tokens in {e.get('tokens_in')} out {e.get('tokens_out')}")
            if e.get("text"):
                print("   said:", e["text"][:200].replace("\n", " "))
        elif kind == "tool":
            flag = "  ERROR" if e.get("error") else ""
            print(f"   tool {e['tool']} {e['args']}  {e['seconds']}s  {e['result_chars']} chars{flag}")
            print("   got:", e["result_start"][:200].replace("\n", " | "))
        elif kind == "answer":
            print("\nANSWER:", e["text"])
        else:
            print(f"\n{kind.upper()}", {k: v for k, v in e.items() if k not in ("task", "event")})
else:
    tasks = []
    for e in steps:
        if e.get("task") not in tasks:
            tasks.append(e.get("task"))
    print(f"\n{'task':7}{'steps':>6}{'tools':>6}{'errors':>7}{'tok in':>8}{'tok out':>8}{'secs':>7}  ending")
    for t in tasks:
        ev = [e for e in steps if e.get("task") == t]
        tools = [e for e in ev if e["event"] == "tool"]
        end = ev[-1]["event"] if ev else ""
        if end == "stop":
            end = "stop: " + ev[-1].get("reason", "")
        print(f"{t:7}{max(e.get('step', 0) for e in ev):>6}{len(tools):>6}"
              f"{sum(e.get('error', False) for e in tools):>7}"
              f"{sum(e.get('tokens_in') or 0 for e in ev):>8}{sum(e.get('tokens_out') or 0 for e in ev):>8}"
              f"{round(sum(e.get('seconds', 0) for e in ev)):>7}  {end}")
    used = Counter(e["tool"] for e in steps if e["event"] == "tool")
    print("\nTool use:", dict(used))
