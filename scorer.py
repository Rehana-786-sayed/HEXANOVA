"""
scorer.py - STEP 4: Check the AI's answers against the verified answers
and make a results report.
"""

import csv
import os
import re
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def is_correct(task, reply):
    """Compare the AI's reply with the true answer."""
    reply = reply.strip().lower()
    if task["answer_kind"] == "number":
        nums = re.findall(r"-?\d+(?:\.\d+)?", reply)
        if not nums:
            return False
        return abs(float(nums[0]) - task["answer"]) <= task.get("tolerance", 0)
    # label answer: the right name must appear, and no other category name
    right = str(task["answer"]).lower()
    others = [k.lower() for k in task["data"] if k.lower() != right]
    found = lambda name: re.search(r"\b" + re.escape(name) + r"\b", reply) is not None
    return found(right) and not any(found(o) for o in others)


def accuracy_table(rows, field):
    total, right = defaultdict(int), defaultdict(int)
    for r in rows:
        total[r[field]] += 1
        right[r[field]] += r["correct"]
    return {k: (right[k], total[k]) for k in sorted(total)}


def write_report(rows, model_name, out_dir):
    # 1. Save every answer to a CSV file (evidence)
    with open(os.path.join(out_dir, "results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    # 2. Accuracy tables
    n_right = sum(r["correct"] for r in rows)
    lines = [f"# Results for model: {model_name}", "",
             f"**Overall accuracy: {n_right}/{len(rows)} = {100 * n_right / len(rows):.1f}%**", ""]
    fields = {"qtype": "Question type", "chart_type": "Chart type",
              "difficulty": "Difficulty", "numbers_shown": "Numbers printed on chart"}
    for field, title in fields.items():
        lines += [f"## By {title}", "", "| Group | Correct | Total | Accuracy |", "|---|---|---|---|"]
        for k, (r, t) in accuracy_table(rows, field).items():
            lines.append(f"| {k} | {r} | {t} | {100 * r / t:.0f}% |")
        lines.append("")

    # 3. Some wrong answers, to show where the AI struggles
    wrong = [r for r in rows if not r["correct"]][:10]
    if wrong:
        lines += ["## Example mistakes", "", "| Task | Question | True answer | AI said |", "|---|---|---|---|"]
        for r in wrong:
            lines.append(f"| {r['task_id']} | {r['question']} | {r['answer']} | {r['ai_reply'][:60]} |")
    with open(os.path.join(out_dir, "results.md"), "w") as f:
        f.write("\n".join(lines) + "\n")

    # 4. A picture of the results
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, field in zip(axes, ["qtype", "difficulty"]):
        tbl = accuracy_table(rows, field)
        if field == "difficulty":
            tbl = {k: tbl[k] for k in ["easy", "medium", "hard"] if k in tbl}
        keys = list(tbl)
        acc = [100 * r / t for r, t in tbl.values()]
        ax.bar(keys, acc, color="tab:blue")
        ax.set_ylim(0, 100)
        ax.set_ylabel("Accuracy (%)")
        ax.set_title(f"Accuracy by {fields[field].lower()}")
        for x, v in zip(keys, acc):
            ax.text(x, v + 2, f"{v:.0f}%", ha="center")
    fig.suptitle(f"Model: {model_name}")
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "results_chart.png"))
    plt.close(fig)
    return n_right
