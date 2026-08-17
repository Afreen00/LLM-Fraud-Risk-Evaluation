"""
Compare two completed model-summary CSV files, e.g. baseline vs improved.
Usage:
python src/compare_runs.py outputs/baseline_model_summary.csv outputs/improved_model_summary.csv
"""

import csv, sys
from pathlib import Path

def load(p):
    with open(p, newline="", encoding="utf-8") as f:
        return {r["model"]:r for r in csv.DictReader(f)}

def pct_change(a,b):
    if a == 0: return None
    return (b-a)/a*100

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python src/compare_runs.py baseline.csv improved.csv")
    a,b=load(sys.argv[1]),load(sys.argv[2])
    for model in sorted(set(a)&set(b)):
        print(model)
        for metric in ["accuracy","false_positive_rate","false_negative_rate","hallucination_rate","weighted_score_100"]:
            x=float(a[model][metric]); y=float(b[model][metric])
            print(f"  {metric}: {x:.4f} -> {y:.4f} ({pct_change(x,y):+.2f}% change)" if x else f"  {metric}: {x:.4f} -> {y:.4f}")
