"""
validate.py - STEP 2: Check that every generated task is correct BEFORE we test any AI.

We re-calculate every answer from the saved data (separately from factory.py)
and also check the images and the variety of the task set.
If a task fails any check, it is reported and removed.
"""

import hashlib
import os
from collections import Counter


def check_task(task, out_dir):
    """Return a list of problems with this task (empty list = task is good)."""
    problems = []
    data = task["data"]
    labels = list(data)

    # 1. Image must exist and not be empty
    img = os.path.join(out_dir, task["image"])
    if not os.path.exists(img) or os.path.getsize(img) == 0:
        problems.append("image missing")

    # 2. Values must be unique, so 'largest'/'smallest' has exactly one right answer
    if len(set(data.values())) != len(data):
        problems.append("tie in values")

    # 3. Re-calculate the answer independently and compare
    q = task["qtype"]
    if q == "count":
        expected = len(labels)
    elif q == "max":
        expected = sorted(labels, key=lambda k: data[k])[-1]
    elif q == "min":
        expected = sorted(labels, key=lambda k: data[k])[0]
    elif q == "compare":
        # the two names are inside the question text
        names = [k for k in labels if k in task["question"]]
        expected = max(names, key=lambda k: data[k]) if len(names) == 2 else None
    elif q == "read_value":
        name = [k for k in labels if f"value of {k}?" in task["question"]]
        expected = data[name[0]] if name else None
    else:
        expected = None

    if expected is None or expected != task["answer"]:
        problems.append(f"answer mismatch (stored={task['answer']}, recomputed={expected})")
    return problems


def validate(tasks, out_dir):
    """Validate all tasks. Returns (good_tasks, report_text)."""
    good, bad = [], []
    for t in tasks:
        p = check_task(t, out_dir)
        (bad if p else good).append((t, p))

    # Variety check: every chart image should be different
    hashes = Counter()
    for img in {t["image"] for t in tasks}:
        with open(os.path.join(out_dir, img), "rb") as f:
            hashes[hashlib.md5(f.read()).hexdigest()] += 1
    duplicates = sum(c - 1 for c in hashes.values())

    lines = [
        "# Task validation report",
        "",
        f"- Tasks generated: {len(tasks)}",
        f"- Tasks passed all checks: {len(good)}",
        f"- Tasks failed: {len(bad)}",
        f"- Unique chart images: {len(hashes)} (duplicate images: {duplicates})",
        "",
        "## Variety of the task set",
    ]
    for field in ["chart_type", "difficulty", "qtype", "numbers_shown"]:
        counts = Counter(str(t[field]) for t in tasks)
        lines.append(f"- {field}: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    if bad:
        lines += ["", "## Failed tasks"] + [f"- {t['task_id']}: {', '.join(p)}" for t, p in bad]

    return [t for t, _ in good], "\n".join(lines) + "\n"
