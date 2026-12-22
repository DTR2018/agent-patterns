# One agent - pure-python

This agent decides whether a synthetic Utah household is eligible for SNAP (food assistance) and, if so, its monthly benefit.

One chat call: no tools, no loop. Everything the model needs is in the prompt, and our code checks the answer.

## What `agent.py` does

1. Loads one case from `shared/data/cases/` and validates it as an `ApplicantCase`.
2. Builds one prompt: instructions, the SNAP policy manual, and the standards for FY2025-FY2027.
3. Makes one Responses API call with JSON output.
4. Validates the reply as a `Determination`; anything else comes back as a `Failure` with a reason.

The model has to pick the fiscal year and do all the arithmetic itself, from the text in front of it. `02-tools` adds tools and an agent loop.

## Setup (uv)

Settings come from the `.env` at the repo root, shared by every exercise (never committed):

```
OPENAI_API_KEY=...
OPENAI_MODEL=...      # any model that supports the Responses API
```

Then, from this folder:

```bash
uv sync
uv run python agent.py          # case C001
uv run python agent.py C005     # any case in shared/data/cases/ (C001-C012)
```

Compare the result with the expected answer in `08-evals/draft-golden/cases.jsonl`.

## Notes

-
