# Utah SNAP Eligibility - Training Policy Manual (FY2025-FY2027)

**For agent-patterns exercises only. Not official guidance.** This manual summarizes federal SNAP rules (7 CFR Part 273) and the USDA cost-of-living standards for fiscal years 2025-2027, as they apply in Utah. It is simplified on purpose; the out-of-scope list in SNAP-100 says what is left out. The numbers are in `standards/fy2025.json`, `fy2026.json` and `fy2027.json`, with their sources. Anyone applying for SNAP should contact the Utah Department of Workforce Services (DWS).

Cite sections by ID (for example `SNAP-300`) in every determination.

---

## SNAP-100 Purpose and scope

A determination answers: is the household eligible, and if so, what is its monthly benefit?

Every case is a Utah application for a full benefit month. Out of scope (do not apply these rules; send the case to human review if one clearly matters): students in higher education, non-citizen eligibility, first-month proration, expedited service, the separate elderly/disabled household rule (165% limit), vehicles, self-employment business-expense deductions, Utah's standard medical deduction (if any; use actual costs), and area waivers of the time limit (assume no waiver applies).

## SNAP-110 Which year's rules apply

SNAP standards change every October 1, at the start of the federal fiscal year (FY). Use the standards for the fiscal year that contains the **application date**:

| Application date | Fiscal year | Standards file |
|---|---|---|
| Oct 1, 2024 - Sep 30, 2025 | FY2025 | `standards/fy2025.json` |
| Oct 1, 2025 - Sep 30, 2026 | FY2026 | `standards/fy2026.json` |
| Oct 1, 2026 - Sep 30, 2027 | FY2027 | `standards/fy2027.json` |

Policy changes that took effect during a year follow their own dates; see SNAP-800 and the change history.

## SNAP-120 Household and definitions

- **Household:** people who live together and buy and prepare food together. Household size is the number of members.
- **Elderly:** age 60 or older.
- **Disabled:** receives SSI or disability benefits, or has a disability verified under SNAP rules. Treat `disabled: true` in the case as meeting this definition.
- **Elderly/disabled household:** a household with at least one elderly or disabled member. These households get different rules in SNAP-200, SNAP-300, SNAP-440 and SNAP-460.

## SNAP-130 Categorical eligibility

If **every** member receives SSI or Utah FEP cash assistance, the household is categorically eligible: skip the asset test (SNAP-200), the gross income test (SNAP-300) and the net income test (SNAP-500). Still compute the benefit (SNAP-400, SNAP-600).

Utah does **not** use broad-based categorical eligibility, so no other household skips these tests.

## SNAP-200 Resources (asset test)

Count cash and money in checking and savings accounts. Do **not** count retirement accounts (401(k), IRA, pension).

Countable resources must be **at or below** the asset limit for the fiscal year:

- Elderly/disabled household: the `elderly_or_disabled_member` limit
- Every other household: the `general` limit

Over the limit: **ineligible**.

## SNAP-300 Gross income test

Gross income is all earned, self-employment and unearned income of every member, before deductions.

Gross income must be **at or below** the 130% gross income limit for the household size. Over the limit: **ineligible**.

Elderly/disabled households do **not** take the gross income test; they take only the net income test.

## SNAP-400 Deductions

Apply these in order to gross income. The result after SNAP-460 (or SNAP-465) is **net income**.

### SNAP-410 Earned income deduction
Subtract 20% of earned and self-employment income.

### SNAP-420 Standard deduction
Subtract the standard deduction for the household size.

### SNAP-430 Dependent care
Subtract dependent care costs paid so a member can work, look for work or attend training.

### SNAP-440 Excess medical deduction
Elderly/disabled households only: subtract unreimbursed medical costs of elderly or disabled members above the $35 monthly threshold.

### SNAP-450 Child support paid
Subtract legally owed child support paid to someone outside the household.

### SNAP-460 Excess shelter deduction
1. Shelter costs = rent or mortgage + property tax and insurance + one Utah utility allowance (below).
2. Excess shelter = shelter costs minus half of income after SNAP-410 to SNAP-450. If this is negative, use 0.
3. Cap the excess shelter at the year's `maximum_excess_shelter_deduction`. **No cap** for elderly/disabled households.

**Utah utility allowance:** use one allowance, not actual bills.

| Household pays separately from rent | Allowance |
|---|---|
| Heating or cooling (furnace, air conditioner or swamp cooler) | `heating_cooling` |
| Other utilities (electric, water, sewer, trash) but no heating or cooling | `other_utilities` |
| Telephone only | `phone_only` |
| No utilities (included in rent) | none |

Internet is never a utility cost (from July 4, 2025; see the change history). If the allowance a case needs has no verified value for that fiscal year, send the case to human review (SNAP-900) and set `monthly_benefit` to null.

### SNAP-465 Homeless households
A household with no fixed home that pays some shelter cost takes the year's `homeless_shelter_deduction` instead of SNAP-460.

## SNAP-500 Net income test

Net income must be **at or below** the 100% net income limit for the household size. Over the limit: **ineligible**.

## SNAP-600 Benefit calculation

1. Multiply net income by 30% and round **up** to the next whole dollar.
2. Benefit = maximum allotment for the household size minus step 1.
3. Households of 1 or 2 that are eligible get at least the year's `minimum_benefit_1_2_person`.
4. Households of 3 or more whose benefit is $0 or less are **ineligible**.

## SNAP-700 Verification

These documents are required before a decision. Use these names in `documents_provided` and `missing_evidence`:

| Document | Required when |
|---|---|
| `proof_of_identity` | Always (the applicant) |
| `proof_of_residency` | Always (lives in Utah) |
| `proof_of_income` | Any member has income |
| `proof_of_disability` | A member is treated as disabled but does not receive SSI |

Any required document missing: the decision is **pending**, `monthly_benefit` is null, and each missing document is listed in `missing_evidence`. Do not guess.

**Conflicting information:** if the case notes or documents conflict about who is in the household (for example, a lease lists an adult who is not on the application), the decision is **pending** and `household_composition` is listed in `missing_evidence`. Do not decide on household size until it is resolved.

## SNAP-800 Time limit for able-bodied adults without dependents (ABAWD)

An adult subject to the time limit can get SNAP for only **3 months in 36** unless they work or take part in qualifying activities at least **80 hours a month**. A member who has used 3 months, is not meeting the 80 hours and has no exception is **ineligible**. If that member is the only member, the household is ineligible.

Which rules apply depends on the **application date**:

### SNAP-810 Applications before July 4, 2025
- Subject to the time limit: ages 18-54.
- Exceptions: medically unfit for work, pregnant, disabled, a household member under 18, veteran, homeless, or age 24 or younger and left foster care at 18.

### SNAP-820 Applications on or after July 4, 2025 (One Big Beautiful Bill Act)
- Subject to the time limit: ages 18-64.
- Exceptions: medically unfit for work, pregnant, disabled, or responsible for a household member **under 14**. Veterans, homeless people and former foster youth no longer have an exception.

## SNAP-900 Human review

Set `needs_human_review` to true when any of these apply:

- The decision is pending
- Any member has self-employment income
- The case notes report conflicting information (for example, household size or income that doesn't match the documents)
- A needed standard has no verified value (SNAP-460)
- Something out of scope (SNAP-100) clearly matters to the decision

---

## Change history

| Date | Change | Sections |
|---|---|---|
| Oct 1, 2024 | FY2025 standards; ABAWD age range 18-54 (Fiscal Responsibility Act phase-in) | SNAP-110, SNAP-810 |
| Jan 17, 2025 | Federal rule allows basic internet costs in utility allowances | SNAP-460 |
| Jul 4, 2025 | One Big Beautiful Bill Act: ABAWD ages 18-64 and narrower exceptions; internet removed from shelter costs; energy-assistance link to the heating/cooling allowance limited to elderly/disabled households | SNAP-460, SNAP-820 |
| Oct 1, 2025 | FY2026 standards | SNAP-110 |
| Oct 1, 2026 | FY2027 standards; elderly/disabled asset limit rises from $4,500 to $4,750 | SNAP-110, SNAP-200 |

Sources are listed in `shared/data/README.md`.
