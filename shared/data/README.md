# Shared data: Utah SNAP eligibility (synthetic cases, real federal standards)

Every pattern version decides the same SNAP applications under the same policy manual.

- **Cases are synthetic.** The people, addresses and amounts are invented.
- **Standards are real.** Income limits, deductions, allotments and asset limits come from the USDA cost-of-living memos for FY2025-FY2027 (sources below).
- **The policy manual is a simplified training summary** of federal rules as applied in Utah, written for these exercises. It is not official guidance.

## Files

| Path | What it is |
|---|---|
| `policy-manual/snap-policy-manual.md` | Rules SNAP-100 to SNAP-900, change history |
| `policy-manual/standards/fy2025.json` | FY2025 standards (Oct 1, 2024 - Sep 30, 2025) |
| `policy-manual/standards/fy2026.json` | FY2026 standards (Oct 1, 2025 - Sep 30, 2026) |
| `policy-manual/standards/fy2027.json` | FY2027 standards (Oct 1, 2026 - Sep 30, 2027) |
| `cases/C001.json` ... `C012.json` | One `ApplicantCase` each (`agent_shared.contracts`) |

`agent_shared.snap.determine(case)` applies the manual in plain code. It drafts the expected answers in `08-evals/draft-golden/`.

## Cases

| Case | FY | Household | What it tests | Expected |
|---|---|---|---|---|
| C001 | 2027 | Parent + 2 children, wages | Full calculation: dependent care, heating/cooling allowance, shelter cap; 401(k) not counted | Eligible |
| C002 | 2027 | 1 adult, wages | Gross income over the 130% limit | Ineligible |
| C003 | 2027 | Couple, wages + unemployment | Gross income $1 under the limit | Eligible |
| C004 | 2027 | Parent + child, wages | Gross income $1 over the limit | Ineligible |
| C005 | 2027 | 1 adult, 67, Social Security | Elderly: no gross test, medical deduction, no shelter cap, minimum benefit, assets under $4,750 | Eligible |
| C006 | 2026 | 1 adult, 66, Social Security | Same savings as C005, but FY2026 asset limit is $4,500 | Ineligible |
| C007 | 2027 | Parent + child, new job | No pay stubs | Pending |
| C008 | 2027 | 1 adult, disability insurance | Disability claimed but not verified | Pending |
| C009 | 2027 | 1 adult on SSI | Categorical eligibility: savings over the limit don't matter | Eligible |
| C010 | 2025 | 1 adult, 58, no income | Time limit before July 4, 2025: age 58 not subject | Eligible |
| C011 | 2027 | 1 adult, 58, no income | Same person after July 4, 2025: subject to the time limit, 3 months used | Ineligible |
| C012 | 2027 | 1 adult, self-employed | Lease lists a second adult (conflict in the notes only) | Pending |

## Known gaps (check before relying on them)

- **Utah utility allowances.** FY2027 values ($532 heating/cooling, $446 other utilities, $61 phone) come from secondary sites quoting DWS Eligibility Manual Table 14; confirm them in the DWS manual. No official FY2025 or FY2026 values were found, so the FY2025-FY2026 cases avoid utility allowances.
- **Simplifications.** See the out-of-scope list in SNAP-100.

## Sources

- FY2027 standards: USDA Food and Nutrition Administration, "SNAP - Fiscal Year 2027 Cost-of-Living Adjustments" (Aug 21, 2026), https://www.usda.gov/sites/default/files/guidance-documents/fna.snap-cola2027.pdf
- FY2026 standards: USDA FNS FY2026 income eligibility standards and maximum allotments/deductions, https://fns-prod.azureedge.us/sites/default/files/resource-files/snap-fy26-incomeEligibilityStandards.pdf and https://fns-prod.azureedge.us/sites/default/files/resource-files/snap-fy26maximumAllotments-deductions.pdf
- FY2025 standards: USDA FNS, "SNAP - Fiscal Year 2025 Cost-of-Living Adjustments" (Aug 2, 2024), https://www.usda.gov/sites/default/files/guidance-documents/FNS.snap-colafy25.pdf
- One Big Beautiful Bill Act provisions: USDA FNS information memorandum (Sep 4, 2025), https://www.usda.gov/sites/default/files/guidance-documents/fns.snap-obbb-implementation.pdf, and ABAWD exceptions memo (Oct 3, 2025), https://www.fns.usda.gov/snap/obbb-abawd-exemptions-implementation
- Federal rules: 7 CFR Part 273
