# Evals

A test harness: inject, execute, capture, score, report.

## What it shows

- `golden/cases.jsonl`: ~20 cases with expected decision and expected tool calls (edited by hand only)
- `check_golden_cases.py`: runs cases, records every span, scores, reports pass rate, latency and cost
- Baseline per architecture; refusal and attack cases must stay at 100%
- Trace reading: find the first failing span, name the layer, fix one thing, rerun

## Run

See the root README setup. Pattern code coming soon.

## Notes

-
