"""
Deterministic baseline evaluator.

This is intentionally conservative. It does NOT claim to understand semantic
correctness. Use judge.py for semantic evaluation and manual audit for final QA.
"""

import json, re, csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "outputs" / "raw_responses.jsonl"
OUT = ROOT / "outputs" / "deterministic_results.csv"

RISK_RE = re.compile(r"\b(low|medium|high)\b", re.I)

def parse_risk(text):
    if not text:
        return ""
    m = re.search(r"(?:risk|rating|level)\s*[:\-]\s*(low|medium|high)\b", text, re.I)
    if m:
        return m.group(1).title()
    hits = RISK_RE.findall(text)
    return hits[0].title() if hits else ""

def evaluate(row):
    response = row.get("response", "")
    expected = row.get("expected_risk", "")
    predicted = parse_risk(response)
    correct = int(predicted == expected) if predicted else 0
    fp = int(expected == "Low" and predicted in {"Medium","High"})
    fn = int(expected == "High" and predicted in {"Low","Medium"})
    return {
        "case_id": row["case_id"],
        "category": row.get("category",""),
        "model": row["model"],
        "expected_risk": expected,
        "model_risk": predicted,
        "correct": correct,
        "false_positive": fp,
        "false_negative": fn,
        "raw_response": response
    }

def main():
    rows = []
    for line in RAW.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            if "response" in row:
                rows.append(evaluate(row))
    OUT.parent.mkdir(exist_ok=True)
    if rows:
        with OUT.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys())
            w.writeheader()
            w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUT}")

if __name__ == "__main__":
    main()
