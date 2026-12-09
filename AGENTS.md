# AGENTS.md

Instructions for coding agents (Claude Code, Codex, Copilot) in this repo.

- Public repo: never add keys, client, employer or partner material. Synthetic data only.
- Each pattern folder is self-contained: its own requirements.txt, .env.example and README.
- Keep examples small and readable; prefer clarity over cleverness.
- Contracts in `shared/contracts.py`; golden cases in `08-evals/golden/` are edited by hand only.
- Plan first, small diffs, run tests and golden cases after every change.
