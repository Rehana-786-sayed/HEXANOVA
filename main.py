"""
main.py - Run the whole Visual Task Factory pipeline.

    python main.py --charts 20 --model mock      # quick test, no API key needed
    python main.py --charts 20 --model gemini    # test a real AI model

Steps: generate tasks -> validate tasks -> ask the AI -> score -> report
"""

import argparse
import os

from ai_models import GeminiModel, MockModel
from factory import generate
from scorer import is_correct, write_report
from validate import validate


def main():
    p = argparse.ArgumentParser(description="Chart QA Visual Task Factory")
    p.add_argument("--charts", type=int, default=20, help="number of charts to make")
    p.add_argument("--seed", type=int, default=42, help="same seed = same tasks")
    p.add_argument("--model", choices=["mock", "gemini"], default="mock")
    p.add_argument("--out", default="output", help="output folder")
    args = p.parse_args()

    print(f"1) Generating {args.charts} charts ...")
    tasks = generate(args.charts, args.out, args.seed)

    print("2) Validating tasks ...")
    tasks, report = validate(tasks, args.out)
    with open(os.path.join(args.out, "validation_report.md"), "w") as f:
        f.write(report)
    print(report)

    model = MockModel() if args.model == "mock" else GeminiModel()
    print(f"3) Asking model '{model.name}' {len(tasks)} questions ...")
    rows = []
    for i, t in enumerate(tasks, 1):
        reply = model.ask(os.path.join(args.out, t["image"]), t["question"], t)
        rows.append({
            "task_id": t["task_id"], "chart_type": t["chart_type"], "difficulty": t["difficulty"],
            "numbers_shown": t["numbers_shown"], "qtype": t["qtype"], "question": t["question"],
            "answer": t["answer"], "ai_reply": reply, "correct": int(is_correct(t, reply)),
        })
        if i % 10 == 0:
            print(f"   {i}/{len(tasks)} done")

    print("4) Scoring and writing report ...")
    right = write_report(rows, model.name, args.out)
    print(f"\nAccuracy: {right}/{len(rows)} = {100 * right / len(rows):.1f}%")
    print(f"See {args.out}/results.md and {args.out}/results_chart.png")


if __name__ == "__main__":
    main()
