# n8n Workflow Blueprint

The n8n layer is the orchestration layer. Python remains responsible for scoring and analysis.

## Workflow
1. Manual Trigger / Schedule
2. Read `data/cases.jsonl` or receive case rows from a spreadsheet
3. Split Into Batches
4. Set model configuration
5. HTTP Request to model gateway
6. Parse response
7. Add metadata: case_id, category, expected_risk, model, run_id
8. Retry failed calls
9. Append raw result to storage
10. Send completed output to Python evaluation
11. Store evaluation result
12. Generate summary

## Why n8n?
- orchestration
- batching
- retries
- logging
- integration with Google Sheets/storage
- easy visibility of workflow state

## Why Python?
- deterministic scoring
- statistical aggregation
- error analysis
- repeatable comparisons
- custom evaluation logic

## Security
Never put API keys directly in workflow nodes. Use n8n credentials/environment variables.
