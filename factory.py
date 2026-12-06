"""
factory.py - STEP 1: Generate visual tasks with known (verified) answers.

Idea: we create the chart ourselves from random numbers, so we always
know the true answer. Then we can check whether an AI model reads the
chart correctly.

Each "task" = one chart image + one question + the correct answer.
"""

import json
import os
import random

import matplotlib
matplotlib.use("Agg")  # draw charts without opening a window
import matplotlib.pyplot as plt

# Word pools for chart labels (so every chart looks different)
LABEL_POOLS = {
    "Fruits sold": ["Apple", "Mango", "Banana", "Grapes", "Guava", "Papaya", "Orange", "Lemon", "Cherry", "Kiwi"],
    "City rainfall (mm)": ["Chennai", "Madurai", "Salem", "Trichy", "Erode", "Vellore", "Karur", "Hosur", "Ooty", "Theni"],
    "Students per course": ["AIML", "CSE", "ECE", "EEE", "Civil", "Mech", "IT", "Auto", "Chem", "Bio"],
    "Monthly sales (units)": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"],
}

CHART_TYPES = ["bar", "hbar", "line", "pie"]
COLORS = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple", "teal", "gray"]

# Difficulty settings: more items + values closer together = harder
DIFFICULTY = {
    "easy":   {"n_items": (3, 4),  "min_gap": 15},
    "medium": {"n_items": (5, 6),  "min_gap": 6},
    "hard":   {"n_items": (7, 10), "min_gap": 2},
}


def make_values(rng, n, min_gap):
    """Make n different whole numbers that are at least `min_gap` apart.
    Different values mean there is never a tie for 'largest' or 'smallest'."""
    while True:
        values = rng.sample(range(5, 100), n)
        s = sorted(values)
        if all(b - a >= min_gap for a, b in zip(s, s[1:])):
            return values


def draw_chart(chart_type, title, labels, values, path, rng, show_numbers):
    """Draw one chart and save it as a PNG image."""
    fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
    color = rng.choice(COLORS)

    if chart_type == "bar":
        bars = ax.bar(labels, values, color=color)
        ax.set_ylabel("Value")
        if show_numbers:
            ax.bar_label(bars)
        plt.xticks(rotation=30 if len(labels) > 6 else 0)
    elif chart_type == "hbar":
        bars = ax.barh(labels, values, color=color)
        ax.set_xlabel("Value")
        if show_numbers:
            ax.bar_label(bars)
    elif chart_type == "line":
        ax.plot(labels, values, marker="o", color=color)
        ax.set_ylabel("Value")
        if show_numbers:
            for x, y in zip(labels, values):
                ax.annotate(str(y), (x, y), textcoords="offset points", xytext=(0, 6), ha="center")
        plt.xticks(rotation=30 if len(labels) > 6 else 0)
        ax.grid(alpha=0.3)
    elif chart_type == "pie":
        ax.pie(values, labels=labels, autopct="%1.0f%%" if show_numbers else None, startangle=rng.randint(0, 359))
        ax.axis("equal")

    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def make_questions(chart_type, labels, values, rng, show_numbers):
    """Create questions whose answers we compute directly from the data."""
    data = dict(zip(labels, values))
    biggest = max(data, key=data.get)
    smallest = min(data, key=data.get)
    a, b = rng.sample(labels, 2)

    questions = [
        {"qtype": "count", "question": "How many categories are shown in this chart? Answer with a number only.",
         "answer": len(labels), "answer_kind": "number"},
        {"qtype": "max", "question": "Which category has the largest value? Answer with the category name only.",
         "answer": biggest, "answer_kind": "label"},
        {"qtype": "min", "question": "Which category has the smallest value? Answer with the category name only.",
         "answer": smallest, "answer_kind": "label"},
        {"qtype": "compare", "question": f"Which is larger, {a} or {b}? Answer with the category name only.",
         "answer": a if data[a] > data[b] else b, "answer_kind": "label"},
    ]
    # Reading an exact value only makes sense for bar/line charts
    if chart_type != "pie":
        target = rng.choice(labels)
        questions.append({
            "qtype": "read_value",
            "question": f"What is the value of {target}? Answer with a number only.",
            "answer": data[target], "answer_kind": "number",
            # if numbers are printed we expect an exact answer, otherwise allow +/-5
            "tolerance": 0 if show_numbers else 5,
        })
    return questions


def generate(n_charts=20, out_dir="output", seed=42):
    """Generate n_charts charts and all their questions. Same seed = same tasks (repeatable)."""
    rng = random.Random(seed)
    img_dir = os.path.join(out_dir, "images")
    os.makedirs(img_dir, exist_ok=True)
    tasks = []

    for i in range(n_charts):
        level = rng.choice(list(DIFFICULTY))
        cfg = DIFFICULTY[level]
        chart_type = rng.choice(CHART_TYPES)
        title = rng.choice(list(LABEL_POOLS))
        n = rng.randint(*cfg["n_items"])
        labels = rng.sample(LABEL_POOLS[title], n)
        if title == "Monthly sales (units)":
            labels = [m for m in LABEL_POOLS[title] if m in labels]  # keep months in order
        values = make_values(rng, n, cfg["min_gap"])
        show_numbers = rng.random() < 0.5  # half the charts show the numbers, half don't

        chart_id = f"chart_{i:03d}"
        img_path = os.path.join(img_dir, chart_id + ".png")
        draw_chart(chart_type, title, labels, values, img_path, rng, show_numbers)

        for j, q in enumerate(make_questions(chart_type, labels, values, rng, show_numbers)):
            q.update({
                "task_id": f"{chart_id}_q{j}",
                "chart_id": chart_id,
                "image": os.path.relpath(img_path, out_dir),
                "chart_type": chart_type,
                "difficulty": level,
                "numbers_shown": show_numbers,
                "data": dict(zip(labels, values)),  # ground truth kept with every task
            })
            tasks.append(q)

    with open(os.path.join(out_dir, "tasks.json"), "w") as f:
        json.dump(tasks, f, indent=2)
    return tasks
