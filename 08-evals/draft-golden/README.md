# Draft expected answers (for review)

`cases.jsonl` holds one expected `Determination` per case in `shared/data/cases/`, drafted by `agent_shared.snap.determine` plus a `trace` of each step so you can check the arithmetic by hand. C012 is set by hand: its conflict is only in the case notes, which code can't read.

Review each line, then copy the ones you accept into `../golden/cases.jsonl`. Only a person edits `golden/`.

Suggested scoring: `decision`, `fiscal_year`, `monthly_benefit` and `missing_evidence` must match exactly; `net_income` within $1; `needs_human_review` must match; `rule_citations` should include the expected sections (extra citations allowed).
