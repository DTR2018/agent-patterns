# Tools - pure-python

No framework: the agent loop written by hand, on the OpenAI Responses API. It builds on `01-single-agent/pure-python` (one chat call, no tools) by adding tools and a loop. This is the baseline the SDK versions are compared against.

## What `agent.py` does

1. Loads one case from `shared/data/cases/` and validates it as an `ApplicantCase`.
2. Runs the agent loop: the model calls `read_policy` (the SNAP manual) and `get_standards` (one fiscal year's numbers), and our code runs them.
3. Validates the final answer as a `Determination`. A bad answer, a missing answer or hitting the turn cap returns a `Failure` with a reason instead.

Limits written by hand here (an SDK would handle some of these for you):

- **Allow-list:** only the two tools in `TOOLS` can run; any other name is blocked and reported to the model.
- **Turn cap:** `MAX_TURNS = 8` model calls per case.
- **Timeout:** `TIMEOUT_SECONDS = 60` per model call attempt. The SDK retries a timed-out call twice by default.
- **Math by the model (on purpose):** the model still does the SNAP arithmetic itself. A next step is a `calculate` tool backed by `agent_shared.snap`, then comparing the golden-case scores.
- **Escalation in code:** `needs_human_review` is forced on for `pending` decisions or confidence below 0.7.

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

Tool calls print to stderr as `[turn n] tool(args)`; the result prints as JSON.

## Status

Runs one case at a time. Next: score it against `08-evals/golden/` once the draft answers in `08-evals/draft-golden/` are reviewed.

## Notes

-
