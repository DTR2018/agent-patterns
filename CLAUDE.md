# agent-patterns

Public repo of small, runnable agent pattern examples. See AGENTS.md for shared rules.

## Commands
- Python and packages: uv only. Never use pip or create venvs by hand.
- Add a package (in a version folder): `uv add <package>`
- Tests (in a version folder): `uv run pytest -q`
- Golden cases (in 08-evals): `uv run python check_golden_cases.py`

## Rules
- Work only inside the version folder named in the task (for example `01-single-agent/anthropic/`); each is self-contained.
- Every version of a pattern must use the same task, `shared/` contracts and data.
- Contracts are in `shared/agent_shared/contracts.py` (import `agent_shared.contracts`). Do not change a schema without updating the golden cases.
- Use only synthetic data from `shared/data/`.
- `tutorials/` hold step-by-step walkthroughs; keep each step a runnable file and keep the steps in order.
- Do not read `.env` or anything under `secrets/`.
- Do not edit `08-evals/golden/` (expected answers are set by hand).

## Way of working
- Plan first. Small diffs, one change per commit.
- Run the tests and golden cases after every change.
