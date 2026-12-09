# agent-patterns

Public repo of small, runnable agent pattern examples. See AGENTS.md for shared rules.

## Commands
- Tests in a pattern folder: `python -m pytest -q`
- Golden cases: `python 08-evals/check_golden_cases.py`

## Rules
- Work only inside the version folder named in the task (for example `01-single-agent/anthropic/`); each is self-contained.
- Every version of a pattern must use the same task, `shared/` contracts and data.
- Contracts are in `shared/contracts.py`. Do not change a schema without updating the golden cases.
- Use only synthetic data from `shared/data/`.
- Do not read `.env` or anything under `secrets/`.
- Do not edit `08-evals/golden/` (expected answers are set by hand).

## Way of working
- Plan first. Small diffs, one change per commit.
- Run the tests and golden cases after every change.
