import json
import time

from agent import run_agent

tasks = json.load(open("tasks/tasks.json", encoding="utf-8"))
results = []

for i, t in enumerate(tasks, 1):
    q = t["question"] + "\nFiles: " + ", ".join(t["files"])
    print(f"\n=== {i}/{len(tasks)}  {t['id']} ===")
    start = time.time()
    try:
        answer = run_agent(q)
    except Exception as e:
        answer = "CRASH: " + str(e)
    secs = round(time.time() - start, 1)
    print("ANSWER:  ", answer[:300])
    print("EXPECTED:", t["answer"])
    results.append({"id": t["id"], "group": t["group"], "answer": answer,
                    "expected": t["answer"], "seconds": secs})
    json.dump(results, open("results.json", "w", encoding="utf-8"), indent=1)

print("\nDone. Saved results.json")
