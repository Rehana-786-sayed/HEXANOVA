# Chart QA Factory: a Visual Task Factory

**Innodata AI Hackathon 2026, Challenge 2 (Visual Task Factory)**
Team: Student 1, Student 2, Student 3, Student 4 (Diploma in AI & ML)

## What it does

AI models can "read" charts, but how accurate are they? This project:

1. **Generates** random charts (bar, horizontal bar, line, pie) from random numbers, so the **true answer is always known**.
2. **Creates questions** for each chart: count the categories, find the largest, find the smallest, compare two categories, and read an exact value.
3. **Validates** every task by recomputing each answer separately and checking for ties, missing images and duplicates.
4. **Asks an AI vision model** (Google Gemini) each question, with the chart image.
5. **Scores** the AI's answers automatically and makes a report showing where the AI succeeds or struggles: by question type, chart type, difficulty level, and whether numbers are printed on the chart.

```
random numbers ─► chart image + question + true answer ─► validate ─► ask AI ─► score ─► report
```

## Project files

| File | What it does |
|---|---|
| `factory.py` | Makes charts and questions with verified answers (3 difficulty levels) |
| `validate.py` | Recomputes every answer and checks quality and variety |
| `ai_models.py` | Sends image and question to Gemini (or to a test "mock" model) |
| `scorer.py` | Checks answers, writes `results.csv`, `results.md`, `results_chart.png` |
| `main.py` | Runs everything in order |
| `test_scorer.py` | Small tests proving the answer checker is correct |

## Setup (about 5 minutes)

**1. Install Python 3.10 or newer** from https://www.python.org (on Windows, tick "Add Python to PATH").

**2. Install the libraries.** Open a terminal in this folder and run:
```bash
pip install -r requirements.txt
```

**3. Quick test, no internet or key needed:**
```bash
python test_scorer.py
python main.py --charts 20 --model mock
```
The `mock` model is a **fake AI that makes random mistakes on purpose**. It only proves the pipeline works. Its numbers are not real AI results.

**4. Get a free Gemini API key** at https://aistudio.google.com/apikey and set it:
```bash
# Windows (Command Prompt)
set GEMINI_API_KEY=your_key_here
# Mac / Linux
export GEMINI_API_KEY=your_key_here
```
Never put the key inside the code or upload it to GitHub.

**5. Test the real AI:**
```bash
python main.py --charts 20 --model gemini --out results_gemini
```
20 charts make about 95 questions. On the free tier, this takes a few minutes. To try another model, set `GEMINI_MODEL`, for example `set GEMINI_MODEL=gemini-3.8-flash`.

## Outputs

| File | Contents |
|---|---|
| `images/` | All generated chart images |
| `tasks.json` | Every task: question, true answer and the data behind the chart |
| `validation_report.md` | Proof that tasks are correct, plus a variety summary |
| `results.csv` | Every question, the true answer, the AI's reply, and right/wrong |
| `results.md` | Accuracy tables and example mistakes |
| `results_chart.png` | Accuracy graph |

## Options

- `--charts N`: number of charts (each chart gives 4 or 5 questions)
- `--seed S`: the same seed always gives the same tasks, so runs can be repeated
- `--out FOLDER`: where results are saved
