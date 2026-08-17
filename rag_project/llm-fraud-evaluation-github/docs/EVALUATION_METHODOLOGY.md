# Evaluation Methodology

## Benchmark
- 100 unique fraud cases
- 6 categories
- 4 test models: Grok, Gemini, Claude, GPT-4o
- 400 model-case evaluations when every model is run against every case

## Evaluation flow
1. Freeze the benchmark cases before model testing.
2. Send the same case prompt to every model.
3. Store raw model responses without overwriting them.
4. Parse the model's risk label and reasoning.
5. Run deterministic checks where possible.
6. Run an LLM-judge pass for semantic dimensions.
7. Manually audit a sample of cases, especially ambiguous and ethical cases.
8. Calculate per-model and per-category metrics.
9. Analyze recurring failure patterns.
10. Improve the evaluation prompt/system instructions only after the baseline is frozen.
11. Re-run the exact same benchmark.
12. Compare baseline vs improved run.

## Important experimental rule
Do not change the test cases between baseline and re-test. If cases change, label it as a new benchmark version.

## Ground truth caution
The Expected_Risk column is a benchmark label, not proof of objective truth. Borderline and ethical cases should have explicit rationale/reference signals and should be periodically reviewed.

## Primary metrics
- Accuracy
- High-risk recall
- High-risk precision
- False-positive rate
- False-negative rate
- Mean reasoning score
- Hallucination rate
- Signal recall
- Weighted evaluation score
- Category-level performance

## Portfolio evidence
Keep:
- benchmark version
- model/version identifiers
- run timestamp
- raw outputs
- evaluation outputs
- scoring rubric
- error taxonomy
- analysis notebook/script
- baseline vs improved comparison
