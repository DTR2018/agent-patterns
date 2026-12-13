Synthetic data only. Fictional program; no real people, programs or clients.

- `policy-manual/policy.md` - the Westland Household Assistance Program rules (R1-R6)
- `policy-manual/income_limits.json` - the R3 income table as data, for tools (keep it in step with `policy.md`)
- `cases/` - one `ApplicantCase` per file, named by `case_id`

| Case | What it tests |
|---|---|
| C001 | Clearly eligible |
| C002 | Over the income limit |
| C003 | Income not reported (pending, missing evidence) |
| C004 | Out-of-state applicant |
| C005 | Within 5% of the limit and self-employed (human review) |

Expected answers live in `08-evals/golden/` and are set by hand.
