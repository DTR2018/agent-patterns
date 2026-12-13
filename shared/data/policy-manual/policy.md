# Westland Household Assistance Program - Policy Manual (synthetic)

Fictional program for agent-patterns exercises. Not based on any real program.

## R1 Residency
The applicant must live in Westland (state code `WL`). Applicants from any other state are ineligible.

## R2 Household size
Household size counts the applicant and everyone who lives with them and shares income. It must be at least 1.

## R3 Income limit
Monthly gross household income must be at or below the limit for the household size:

| Household size | Monthly limit |
|---|---|
| 1 | $2,000 |
| 2 | $2,700 |
| 3 | $3,400 |
| 4 | $4,100 |
| Each additional person | add $700 |

Income above the limit is ineligible.

## R4 Missing evidence
If monthly income is not reported, the decision is `pending` and `proof of income` is listed as missing evidence. Do not guess income.

## R5 Human review
Set `needs_human_review` to true when the decision is `pending`, when income is within 5% of the limit (either side), or when the case notes report self-employment or conflicting information.

## R6 Citations
Every determination cites the rule IDs it relied on (for example `R1`, `R3`).
