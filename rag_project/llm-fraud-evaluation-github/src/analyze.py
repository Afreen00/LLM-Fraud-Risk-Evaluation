"""
Aggregate evaluation results after judge.py has produced judge_results.jsonl.
No scores are invented: missing fields remain missing.
"""

import json, csv
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
INFILE = ROOT / "outputs" / "judge_results.jsonl"
OUTFILE = ROOT / "outputs" / "model_summary.csv"
CATFILE = ROOT / "outputs" / "category_summary.csv"

def mean(vals):
    vals = [float(v) for v in vals if v not in ("", None)]
    return sum(vals)/len(vals) if vals else None

def main():
    rows = [json.loads(x) for x in INFILE.read_text(encoding="utf-8").splitlines() if x.strip()]
    valid = [r for r in rows if "error" not in r]

    by_model = defaultdict(list)
    by_cat = defaultdict(list)

    # Category is recovered from the case dataset.
    cases = {}
    for line in (ROOT/"data/cases.jsonl").read_text(encoding="utf-8").splitlines():
        c=json.loads(line); cases[c["Case_ID"]]=c["Category"]

    for r in valid:
        r["category"] = cases.get(r["case_id"], "")
        by_model[r["candidate_model"]].append(r)
        by_cat[(r["candidate_model"], r["category"])].append(r)

    model_out=[]
    for model, rs in sorted(by_model.items()):
        scores=[]
        for r in rs:
            rq = r.get("reasoning_quality")
            sr = r.get("signal_recall")
            corr = r.get("correct")
            if corr is not None and rq is not None:
                risk_score = float(corr)
                signal_score = float(sr) if sr is not None else 0.0
                fp_control = 1 - int(r.get("false_positive",0))
                fn_control = 1 - int(r.get("false_negative",0))
                weighted = 40*risk_score + 20*signal_score + 15*fp_control + 15*fn_control + 10*(float(rq)/5)
                scores.append(weighted)
        model_out.append({
            "model": model,
            "n": len(rs),
            "accuracy": mean([r.get("correct") for r in rs]),
            "false_positive_rate": mean([r.get("false_positive") for r in rs]),
            "false_negative_rate": mean([r.get("false_negative") for r in rs]),
            "hallucination_rate": mean([int(r.get("hallucination",0)>0) for r in rs]),
            "mean_reasoning_quality": mean([r.get("reasoning_quality") for r in rs]),
            "mean_signal_recall": mean([r.get("signal_recall") for r in rs]),
            "weighted_score_100": mean(scores)
        })

    with OUTFILE.open("w", newline="", encoding="utf-8") as f:
        w=csv.DictWriter(f, fieldnames=model_out[0].keys() if model_out else ["model"])
        w.writeheader(); w.writerows(model_out)

    cat_out=[]
    for (model, cat), rs in sorted(by_cat.items()):
        cat_out.append({
            "model": model, "category": cat, "n": len(rs),
            "accuracy": mean([r.get("correct") for r in rs]),
            "hallucination_rate": mean([int(r.get("hallucination",0)>0) for r in rs]),
            "mean_reasoning_quality": mean([r.get("reasoning_quality") for r in rs]),
            "mean_signal_recall": mean([r.get("signal_recall") for r in rs])
        })
    with CATFILE.open("w", newline="", encoding="utf-8") as f:
        w=csv.DictWriter(f, fieldnames=cat_out[0].keys() if cat_out else ["model","category"])
        w.writeheader(); w.writerows(cat_out)

if __name__ == "__main__":
    main()
