---
name: case-review
description: Review one synthetic SNAP case and list which policy manual sections apply. Use when asked to review or explain a case by ID, such as C005.
argument-hint: <case-id>
context: fork
agent: Explore
allowed-tools: Read, Grep, Glob
disallowed-tools: Edit, Write, Bash
---
Review case $ARGUMENTS.

1. Read shared/data/cases/$ARGUMENTS.json.
2. Search shared/data/policy-manual/snap-policy-manual.md and shared/data/policy-manual/standards/ for the sections that apply to this household.
3. Report in under 15 lines:
   - the household facts that matter for eligibility and benefit
   - each policy section that applies (SNAP-xxx), with one line on why
   - anything missing from the case that the policy would need

Do not change any files. Do not compute the benefit; the calculator does that.