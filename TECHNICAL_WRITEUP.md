# Technical write-up: Chart QA Factory

## Problem
Multimodal AI models answer questions about charts, but it is hard to know how accurate they are, because real-world charts don't come with checked answers. We need a **factory** that keeps producing new chart tasks with **guaranteed-correct answers**, so any model can be tested fairly and automatically.

## Approach

**1. Answers come first.** Each chart is drawn *from* random data, so the correct answer is calculated from the data, not by a human or an AI. That makes every answer verifiable.

**2. Meaningful variation.** Tasks vary along several dimensions:
- Chart type: bar, horizontal bar, line, pie
- Topic and labels: fruits, cities, courses, months
- Difficulty: *easy* (3-4 items, values ≥15 apart), *medium* (5-6 items, ≥6 apart), *hard* (7-10 items, ≥2 apart, rotated labels)
- Numbers printed on the chart or hidden
- Question types: count, largest, smallest, compare two, read a value

A fixed random seed makes every task set **repeatable**. A new seed gives a new set.

**3. Validation before testing.** `validate.py` recomputes every answer with separate code, rejects ties (so "largest" always has one right answer), checks that every image exists, and checks that no two images are the same. It writes a variety summary, so the judges can see the spread of tasks.

**4. Fair automatic scoring.**
- Name answers are correct only when the right name appears and no other category name does, so a model can't name several categories to get a hit.
- Number answers must be exact when the numbers are printed on the chart, and within ±5 when the model has to estimate from the axis.
- `test_scorer.py` proves these rules on 10 test cases.

**5. Insight report.** Accuracy is broken down by question type, chart type, difficulty and printed numbers, with a list of example mistakes. This shows *where* a model struggles, for example on hard charts or when reading values from the axis.

## Results
*(Team: paste the overall accuracy and 2-3 findings from `results_gemini/results.md` here after the Gemini run.)*

- Model tested:
- Overall accuracy:
- Hardest question type:
- Effect of difficulty:
- Effect of printed numbers:

## Practical impact
AI companies need evaluation data that is fresh (not already in the model's training data), correct and varied. This factory can create unlimited new chart tasks in seconds, with answers that are guaranteed correct, and point to where a model is weakest. Teams can use it to test or compare models before using them for reports or dashboards.

## Limitations and next steps
- Add more chart types, such as stacked bars, scatter plots and tables.
- Add harder questions, such as "difference between A and B" or "which month had the biggest increase?".
- Add visual noise (blur, low resolution, rotation) to test robustness.
- Compare several models side by side.

## Tools
Python, matplotlib (chart generation), requests (Gemini API), and Google Gemini as the vision model under test.
