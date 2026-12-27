"""Shows whether search finds the expected figures. Uses no Gemini calls. Run: python check.py"""
import json
from app.services import retriever

norm = lambda s: s.lower().replace(",", "")
with open("app/evaluation/test_questions.json", encoding="utf-8") as f:
    cases = [c for c in json.load(f) if c["expected_values"]]
passed = 0
for c in cases:
    text = norm(" ".join(h["text"] for h in retriever.retrieve(c["question"])))
    missing = [v for v in c["expected_values"] if norm(v) not in text]
    passed += not missing
    print("OK  " if not missing else "MISS", c["question"], missing or "")
print(f"{passed}/{len(cases)} questions have the expected figures in the search results")
