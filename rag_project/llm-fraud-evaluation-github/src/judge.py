"""
LLM-as-a-judge evaluator.

Uses the same OpenAI-compatible gateway as run_models.py.
The judge receives the case, expected risk, candidate model response and rubric.
Judge outputs are saved separately so they can be audited.
"""

import json, os, time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "outputs" / "raw_responses.jsonl"
OUT = ROOT / "outputs" / "judge_results.jsonl"
RUBRIC = json.loads((ROOT / "rubric" / "rubric.json").read_text(encoding="utf-8"))
PROMPT = (ROOT / "prompts" / "judge_prompt.txt").read_text(encoding="utf-8")

BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
API_KEY = os.getenv("OPENROUTER_API_KEY")
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "REPLACE_WITH_JUDGE_MODEL_ID")

def call_judge(prompt):
    if not API_KEY:
        raise RuntimeError("Set OPENROUTER_API_KEY.")
    r = requests.post(
        f"{BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        json={"model": JUDGE_MODEL,
              "messages":[{"role":"system","content":"Return valid JSON only."},
                          {"role":"user","content":prompt}],
              "temperature":0},
        timeout=90
    )
    r.raise_for_status()
    text = r.json()["choices"][0]["message"]["content"]
    # Strip common markdown fences.
    text = text.strip().removeprefix("```json").removesuffix("```").strip()
    return json.loads(text)

def main():
    if "REPLACE_WITH" in JUDGE_MODEL:
        raise RuntimeError("Set JUDGE_MODEL to an actual model ID.")
    rows = [json.loads(x) for x in RAW.read_text(encoding="utf-8").splitlines() if x.strip()]
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("a", encoding="utf-8") as f:
        for row in rows:
            if "response" not in row:
                continue
            prompt = (
                PROMPT
                .replace("{case}", row["case_id"] + " | " + row["category"] + "\n" + row.get("response", ""))
                .replace("{expected_risk}", row["expected_risk"])
                .replace("{model}", row["model"])
                .replace("{response}", row["response"])
            )
            try:
                result = call_judge(prompt)
                result.update({
                    "case_id": row["case_id"],
                    "candidate_model": row["model"],
                    "judge_model": JUDGE_MODEL
                })
                f.write(json.dumps(result, ensure_ascii=False) + "\n")
                f.flush()
                time.sleep(0.5)
            except Exception as e:
                f.write(json.dumps({"case_id":row["case_id"],"candidate_model":row["model"],"error":str(e)})+"\n")
                f.flush()

if __name__ == "__main__":
    main()
