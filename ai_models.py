"""
ai_models.py - STEP 3: Ask an AI model a question about a chart image.

Two options:
  - GeminiModel: a real vision AI from Google (needs a free API key from
    https://aistudio.google.com/apikey , saved in the GEMINI_API_KEY variable)
  - MockModel:   a fake "AI" that makes random mistakes on purpose. It only
    exists to test the pipeline without internet or an API key.
    Its results are NOT a real AI's results.
"""

import base64
import os
import random
import time

import requests


class GeminiModel:
    def __init__(self, model_name=None):
        self.api_key = os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            raise SystemExit("Please set GEMINI_API_KEY first (see README, step 3).")
        self.name = model_name or os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")

    def ask(self, image_path, question, task=None):
        with open(image_path, "rb") as f:
            image_b64 = base64.b64encode(f.read()).decode()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.name}:generateContent"
        body = {"contents": [{"parts": [
            {"inline_data": {"mime_type": "image/png", "data": image_b64}},
            {"text": question},
        ]}]}
        for attempt in range(4):  # retry if we hit the free-tier rate limit
            r = requests.post(url, json=body, headers={"x-goog-api-key": self.api_key}, timeout=60)
            if r.status_code == 429:
                time.sleep(10 * (attempt + 1))
                continue
            r.raise_for_status()
            try:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            except (KeyError, IndexError):
                return ""
        return "ERROR: rate limited"


class MockModel:
    """Simulated AI for testing only. It reads the true data, then makes
    more mistakes on hard charts and when numbers are hidden."""

    name = "mock (simulated, for testing only)"

    def __init__(self, seed=7):
        self.rng = random.Random(seed)

    def ask(self, image_path, question, task):
        data = task["data"]
        error_chance = {"easy": 0.05, "medium": 0.15, "hard": 0.35}[task["difficulty"]]
        if not task["numbers_shown"]:
            error_chance += 0.10
        wrong = self.rng.random() < error_chance
        q = task["qtype"]
        if q == "count":
            return str(len(data) + (self.rng.choice([-1, 1]) if wrong else 0))
        if q == "read_value":
            true = task["answer"]
            if wrong:
                return str(true + self.rng.randint(6, 15) * self.rng.choice([-1, 1]))
            # a correct reader is exact when numbers are printed, close otherwise
            return str(true if task["numbers_shown"] else true + self.rng.randint(-3, 3))
        if wrong:
            return self.rng.choice([k for k in data if k != task["answer"]])
        return f"{task['answer']}."
