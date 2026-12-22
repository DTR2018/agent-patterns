# AGENTS.md

Instructions for coding agents (Codex, Claude Code, Copilot) in this repo.

Public repo of small, runnable agent pattern examples. Readers learn from this code, so clarity beats cleverness. Never add keys, client, employer or partner material.

## Layout
- `NN-pattern/<version>/` - one self-contained uv project per version: `anthropic/`, `openai/`, `google/`, `pure-python/`, `langgraph/`. Each has its own pyproject.toml, uv.lock and README.
- `shared/agent_shared/contracts.py` - contracts (import `agent_shared.contracts`)
- `shared/data/` - synthetic data; the only data allowed
- `08-evals/` - golden cases and checker
- Settings come from the one `.env` at the repo root, shared by every version.

## Commands
- uv only. Never use pip or create venvs by hand.
- Add a package (in a version folder): `uv add <package>`
- Tests (in a version folder): `uv run pytest -q`
- Golden cases (in `08-evals`): `uv run python check_golden_cases.py`

## Scope
- Edit only the version folder named in the task. Never import from another version folder.
- Every version of a pattern uses the same task, contracts and data. If a change would break that, stop and list the other versions affected.
- Treat `shared/` as read-only unless the task names it.
- Never edit `08-evals/golden/`. If a schema change affects it, stop and propose the new cases for me to set by hand.
- Coding agents: never open or print `.env` or anything under `secrets/`. Example code loads settings from the root `.env` only through its settings loader.

## Agent code
- Use each SDK's own idioms; do not build a common wrapper across providers.
- Keep the pattern visible: no helper that hides the agent loop.
- Every loop has a max-step limit; every model call has a timeout.
- Keep model names in one config location. Do not change them or rely on memory for model IDs or SDK signatures; check the installed package or current docs.
- Validate model output against the contract; handle failure explicitly.
- Unit tests never call a live model.

## Done means
- Tests pass in the version folder, and golden cases pass once `08-evals/check_golden_cases.py` exists.
- The version's README still matches the code and run command.
- One change per commit.