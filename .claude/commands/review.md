---
description: Review a folder against the repo rules
argument-hint: <folder>
---
Review the folder $ARGUMENTS against the rules in AGENTS.md:
- uv only; no pip or hand-made venvs
- contracts imported from agent_shared.contracts
- synthetic data from shared/data only
- settings read from the root .env only through the settings loader; no other reads of .env, and none of secrets/
- a max-step limit on every loop; a timeout on every model call
List each violation with file and line. If there are none, say so. Do not change any files.