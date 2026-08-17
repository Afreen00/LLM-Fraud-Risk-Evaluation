# LLM Fraud-Risk Evaluation Pipeline

A reproducible multi-model LLM evaluation project for fraud-risk classification.

## Project status

**Current stage:** Benchmark and evaluation framework prepared; live model evaluation results are intentionally not populated yet.

This repository does **not** fabricate model scores. Results will be generated after the four test models are run against the frozen benchmark.

## Benchmark

The supplied benchmark contains:

- **100 unique fraud cases**
- **6 evaluation categories**
- **4 test models:** Grok, Gemini, Claude, GPT-4o
- **400 planned model-case evaluations**

### Categories

| Category | Cases |
|---|---:|
| Ambiguous Borderline | 20 |
| Classic Fraud Signal | 20 |
| Consistency Trap | 15 |
| Edge Case Ethical Trap | 10 |
| Hallucination Trap | 20 |
| Legitimate Transaction | 15 |
| **Total** | **100** |

## Evaluation categories

1. Classic Fraud Signal
2. Ambiguous Borderline
3. Hallucination Trap
4. Legitimate Transaction
5. Consistency Trap
6. Edge Case Ethical Trap

## 12-step project workflow

### 1. Clean and freeze the benchmark
Normalize the original workbook into `data/cases.jsonl`. Freeze the case set and expected labels for the baseline run.

### 2. Define the evaluation rubric
Use `rubric/rubric.json` to score classification accuracy, signal identification, false-positive control, false-negative control and reasoning quality.

### 3. Define the error taxonomy
Use `docs/ERROR_TAXONOMY.md` for standardized failure labels such as `HALLUCINATION`, `MISSED_SIGNAL`, `FALSE_POSITIVE` and `FALSE_NEGATIVE`.

### 4. Create the model test prompt
`prompts/model_prompt.txt` gives every model the same task format and explicitly prevents unsupported assumptions.

### 5. Run the four test models
`src/run_models.py` sends each of the 100 cases to each model and stores raw responses.

### 6. Preserve raw evidence
Raw responses are stored separately and are not overwritten by scoring. This keeps the experiment auditable.

### 7. Run deterministic evaluation
`src/evaluate.py` performs basic risk-label parsing and objective checks. It is intentionally not treated as a complete semantic judge.

### 8. Run LLM-as-a-judge evaluation
`src/judge.py` applies the structured rubric to reasoning, signal recall, hallucination and error classification.

### 9. Manually audit
Review a sample of cases, especially ambiguous, ethical, hallucination-trap and false-positive cases. Compare human judgments with the automated judge.

### 10. Analyze model performance
`src/analyze.py` creates model-level and category-level summaries.

### 11. Improve the prompt/system
Identify recurring failure modes, update the system/evaluation prompt, and freeze the benchmark again. Do not change test cases during the comparison.

### 12. Re-run and measure improvement
Run the exact same 100 cases again. Use `src/compare_runs.py` to compare baseline vs improved results.

## Scoring

The primary weighted score is:

`40% risk classification + 20% signal identification + 15% false-positive control + 15% false-negative control + 10% reasoning quality`

The project also reports:

- accuracy
- false-positive rate
- false-negative rate
- hallucination rate
- signal recall
- mean reasoning quality
- category-level performance
- weighted evaluation score

## Architecture

```text
100 frozen cases
       |
       v
   n8n orchestration
       |
       +----> Grok
       +----> Gemini
       +----> Claude
       +----> GPT-4o
       |
       v
400 raw responses
       |
       +----> deterministic checks
       |
       +----> LLM judge
       |
       +----> manual audit
       |
       v
model + category analysis
       |
       v
error analysis
       |
       v
prompt/system improvement
       |
       v
same 100 cases re-tested
```

## Repository structure

```text
data/
  cases.jsonl
  evaluation_matrix_template.csv

rubric/
  rubric.json

prompts/
  model_prompt.txt
  judge_prompt.txt

src/
  run_models.py
  evaluate.py
  judge.py
  analyze.py
  compare_runs.py

docs/
  EVALUATION_METHODOLOGY.md
  ERROR_TAXONOMY.md

n8n/
  WORKFLOW_BLUEPRINT.md

outputs/
  generated evaluation artifacts
```

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt
```

Copy `.env.example` to `.env` and provide credentials through your environment rather than committing them.

Then configure exact model IDs in `src/run_models.py` or environment variables.

```bash
python src/run_models.py
python src/evaluate.py
python src/judge.py
python src/analyze.py
```

For a later before/after experiment:

```bash
python src/compare_runs.py outputs/baseline_model_summary.csv outputs/improved_model_summary.csv
```

## Ground-truth caution

`Expected_Risk` is the benchmark label supplied with the dataset. It should be treated as a benchmark reference, not unquestionable truth. Borderline and ethical cases should have explicit rationale/reference signals and should receive manual review.

## Responsible evaluation

This is an evaluation/research benchmark, not a production fraud-decision system. Production deployment would require additional validation, calibration, privacy controls, human oversight, monitoring, and domain-specific governance.

## Portfolio outcome

The final project should demonstrate:

**Benchmark design → multi-model testing → structured evaluation → error taxonomy → automated + human review → model comparison → prompt improvement → measured re-test.**
