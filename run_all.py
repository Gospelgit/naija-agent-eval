import json
import os
import sys
import time
from datetime import datetime

import agent
from agent import run_agent

# Pick the model: python run_all.py gemma3:4b  (default is qwen3:8b)
if len(sys.argv) > 1:
    agent.MODEL = sys.argv[1]

# Check the model can use tools before spending 30 minutes on it
problem = agent.check_model()
if problem:
    print(f"Can't run {agent.MODEL}: {problem}")
    sys.exit(1)
print(f"Model: {agent.MODEL}")

tasks = json.load(open("tasks/tasks.json", encoding="utf-8"))

# Every run gets its own name, e.g. 2026-12-24_1930_qwen3-8b
run_id = datetime.now().strftime("%Y-%m-%d_%H%M") + "_" + agent.MODEL.replace(":", "-")
os.makedirs("runs", exist_ok=True)
log_path = f"runs/{run_id}.jsonl"
results = []

with open(log_path, "w", encoding="utf-8") as log_file:
    # First line: the settings this run used, so it can be compared later
    log_file.write(json.dumps({"event": "run_start", "run_id": run_id, "model": agent.MODEL,
                               "max_steps": agent.MAX_STEPS, "rules": agent.RULES,
                               "tools": [t["function"]["name"] for t in agent.TOOLS]}) + "\n")

    for i, t in enumerate(tasks, 1):
        q = t["question"] + "\nFiles: " + ", ".join(t["files"])
        print(f"\n=== {i}/{len(tasks)}  {t['id']} ===")
        steps = []
        start = time.time()
        try:
            answer = run_agent(q, log=steps)
        except Exception as e:
            answer = "CRASH: " + str(e)
            steps.append({"event": "crash", "error": str(e)})
        secs = round(time.time() - start, 1)

        # One line per step, each tagged with the task
        for s in steps:
            log_file.write(json.dumps({"task": t["id"], **s}, default=str) + "\n")
        log_file.flush()

        print("ANSWER:  ", answer[:300])
        print("EXPECTED:", t["answer"])
        results.append({"id": t["id"], "group": t["group"], "answer": answer,
                        "expected": t["answer"], "seconds": secs,
                        "steps": max([s.get("step", 0) for s in steps] or [0]),
                        "tokens_in": sum(s.get("tokens_in") or 0 for s in steps),
                        "tokens_out": sum(s.get("tokens_out") or 0 for s in steps)})
        json.dump(results, open(f"runs/{run_id}_results.json", "w", encoding="utf-8"), indent=1)

json.dump(results, open("results.json", "w", encoding="utf-8"), indent=1)
print(f"\nDone. Log: {log_path}")
print(f"Results: runs/{run_id}_results.json (also copied to results.json)")
