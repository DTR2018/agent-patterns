# AGENTS.md

Instructions for coding agents (Claude Code, Codex, Copilot) in this repo.

- Public repo: never add keys, client, employer or partner material. Synthetic data only.
- Layout is pattern first, then version (`anthropic/`, `openai/`, `google/`, or vendor-neutral). Each version folder is a self-contained uv project: its own pyproject.toml, uv.lock and README. Settings come from the one `.env` at the repo root, shared by every version. Use uv (`uv add`, `uv run`), not pip.
- Keep examples small and readable; prefer clarity over cleverness.
- Contracts in `shared/agent_shared/contracts.py`; golden cases in `08-evals/golden/` are edited by hand only.
- Small diffs; run tests, and golden cases once the checker exists, after every change.
