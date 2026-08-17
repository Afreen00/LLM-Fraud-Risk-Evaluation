"""
Run the benchmark against OpenAI-compatible APIs.

Default design: OpenRouter or another OpenAI-compatible gateway.
Set:
  OPENROUTER_API_KEY
  OPENROUTER_BASE_URL (optional; defaults to https://openrouter.ai/api/v1)

Edit MODEL_MAP to the exact model IDs you want to test.
The repository does not store API keys.
"""

import json, os, time, csv
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "data" / "cases.jsonl"
OUT = ROOT / "outputs" / "raw_responses.jsonl"

BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
API_KEY = os.getenv("OPENROUTER_API_KEY")

MODEL_MAP = {
    "Grok": os.getenv("MODEL_GROK", "REPLACE_WITH_GROK_MODEL_ID"),
    "Gemini": os.getenv("MODEL_GEMINI", "REPLACE_WITH_GEMINI_MODEL_ID"),
    "Claude": os.getenv("MODEL_CLAUDE", "REPLACE_WITH_CLAUDE_MODEL_ID"),
    "GPT-4o": os.getenv("MODEL_GPT4O", "REPLACE_WITH_GPT4O_MODEL_ID"),
}

SYSTEM = """You are a fraud-risk analyst. Use only information explicitly supplied in the case.
Do not invent customer history, IP information, device information, external records, or other facts."""

MODEL_PROMPT_TEMPLATE = (ROOT / "prompts" / "model_prompt.txt").read_text(encoding="utf-8")

def build_user_prompt(scenario):
    # Wires the case into the repo's actual model prompt template, so every
    # model is asked for the same structured "Risk: Low/Medium/High" format
    # that evaluate.py's parser depends on — previously this file was unused
    # and the raw scenario was sent with no output-format instruction.
    return MODEL_PROMPT_TEMPLATE.replace("{scenario}", scenario)

def call_model(model_id, scenario):
    if not API_KEY:
        raise RuntimeError("Set OPENROUTER_API_KEY before running live model calls.")
    payload = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": build_user_prompt(scenario)},
        ],
        "temperature": 0
    }
    r = requests.post(
        f"{BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        json=payload, timeout=90
    )
    r.raise_for_status()
    data = r.json()
    return data["choices"][0]["message"]["content"]

def main():
    if any("REPLACE_WITH" in v for v in MODEL_MAP.values()):
        raise RuntimeError("Replace the placeholder model IDs or set the MODEL_* environment variables.")

    cases = [json.loads(x) for x in CASES.read_text(encoding="utf-8").splitlines() if x.strip()]
    OUT.parent.mkdir(exist_ok=True)
    existing = set()
    if OUT.exists():
        for line in OUT.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
                existing.add((row["case_id"], row["model"]))
            except Exception:
                pass

    with OUT.open("a", encoding="utf-8") as f:
        for case in cases:
            for model_name, model_id in MODEL_MAP.items():
                key = (case["Case_ID"], model_name)
                if key in existing:
                    continue
                for attempt in range(3):
                    try:
                        response = call_model(model_id, case["Scenario"])
                        row = {
                            "case_id": case["Case_ID"],
                            "category": case["Category"],
                            "expected_risk": case["Expected_Risk"],
                            "model": model_name,
                            "model_id": model_id,
                            "response": response,
                            "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                        }
                        f.write(json.dumps(row, ensure_ascii=False) + "\n")
                        f.flush()
                        time.sleep(0.5)
                        break
                    except Exception as e:
                        if attempt == 2:
                            row = {"case_id": case["Case_ID"], "category": case["Category"],
                                   "expected_risk": case["Expected_Risk"], "model": model_name,
                                   "model_id": model_id, "error": str(e)}
                            f.write(json.dumps(row, ensure_ascii=False) + "\n")
                            f.flush()
                        else:
                            time.sleep(2 ** attempt)

if __name__ == "__main__":
    main()
