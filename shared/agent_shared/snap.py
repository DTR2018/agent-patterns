"""Reference SNAP calculator: the policy manual written as plain code.

Used to draft expected answers (08-evals) and, in later patterns, as a tool.
It follows shared/data/policy-manual/snap-policy-manual.md section by section,
and returns a Determination plus a step-by-step trace for checking by hand.
"""

import json
import math
from datetime import date

from agent_shared import DATA_DIR
from agent_shared.contracts import ApplicantCase, Determination

STANDARDS_DIR = DATA_DIR / "policy-manual" / "standards"
OBBB_DATE = date(2025, 7, 4)  # One Big Beautiful Bill Act enacted (SNAP-820)


def fiscal_year(day: date) -> int:
    """SNAP-110: the federal fiscal year starts on October 1."""
    return day.year + 1 if day.month >= 10 else day.year


def load_standards(year: int) -> dict:
    path = STANDARDS_DIR / f"fy{year}.json"
    if not path.is_file():
        raise ValueError(f"no standards for FY{year}")
    return json.loads(path.read_text(encoding="utf-8"))


def by_size(table: dict, size: int) -> float:
    sizes = table["by_household_size"]
    largest = max(int(s) for s in sizes)
    if size <= largest:
        return sizes[str(size)]
    return sizes[str(largest)] + (size - largest) * table["each_additional"]


def standard_deduction(std: dict, size: int) -> float:
    return std[str(size)] if size <= 5 else std["6_or_more"]


def abawd_blocked(case: ApplicantCase) -> list[str]:
    """SNAP-800: members who have hit the time limit with no exception."""
    new_rules = case.application_date >= OBBB_DATE
    max_age = 64 if new_rules else 54
    child_age = 14 if new_rules else 18
    has_child = any(m.age < child_age for m in case.members)
    blocked = []
    for m in case.members:
        if not 18 <= m.age <= max_age:
            continue
        exception = m.unfit_for_work or m.pregnant or m.disabled or has_child
        if not new_rules:
            exception = exception or m.veteran or case.expenses.homeless
        if exception or m.work_hours_per_month >= 80 or m.abawd_months_used < 3:
            continue
        blocked.append(m.member_id)
    return blocked


def determine(case: ApplicantCase) -> tuple[Determination, list[str]]:
    """Apply the manual to one case. Conflicts described only in the case notes
    (SNAP-700, household composition) are not visible to code; see 08-evals."""
    trace: list[str] = []
    cites: list[str] = ["SNAP-110"]
    year = fiscal_year(case.application_date)
    std = load_standards(year)
    size = case.household_size
    elderly_disabled = any(m.age >= 60 or m.disabled for m in case.members)
    review = any(i.kind == "self_employment" for i in case.income)
    trace.append(f"FY{year}; household size {size}; elderly/disabled household: {elderly_disabled}")

    def result(decision, net=None, benefit=None, missing=(), why=""):
        needs_review = review or decision == "pending"
        return (
            Determination(
                decision=decision, fiscal_year=year,
                net_income=None if net is None else round(net, 2),
                monthly_benefit=benefit, rule_citations=sorted(set(cites)),
                missing_evidence=list(missing), confidence=1.0,
                needs_human_review=needs_review, explanation=why,
            ),
            trace,
        )

    # SNAP-700 verification
    required = ["proof_of_identity", "proof_of_residency"]
    if case.income:
        required.append("proof_of_income")
    if any(m.disabled and not m.receives_ssi for m in case.members):
        required.append("proof_of_disability")
    missing = [d for d in required if d not in case.documents_provided]
    if missing:
        cites.append("SNAP-700")
        trace.append(f"missing documents: {missing}")
        return result("pending", missing=missing, why="Required documents missing.")

    # SNAP-800 time limit (single-member households only in these cases)
    blocked = abawd_blocked(case)
    if blocked:
        cites.append("SNAP-820" if case.application_date >= OBBB_DATE else "SNAP-810")
        trace.append(f"time limit reached, no exception: {blocked}")
        if len(blocked) == size:
            return result("ineligible", benefit=0, why="Time limit reached with no exception.")
        raise NotImplementedError("partial ABAWD households are out of scope for these cases")
    if any(18 <= m.age <= 64 for m in case.members):
        cites.append("SNAP-820" if case.application_date >= OBBB_DATE else "SNAP-810")

    categorical = all(m.receives_ssi or m.receives_fep for m in case.members)
    if categorical:
        cites.append("SNAP-130")
        trace.append("categorically eligible: skip asset, gross and net tests")

    # SNAP-200 resources
    countable = sum(r.amount for r in case.resources if r.kind != "retirement")
    limit_key = "elderly_or_disabled_member" if elderly_disabled else "general"
    asset_limit = std["asset_limit"][limit_key]
    trace.append(f"countable resources {countable:.2f}, limit {asset_limit}")
    if not categorical:
        cites.append("SNAP-200")
        if countable > asset_limit:
            return result("ineligible", benefit=0, why="Countable resources over the limit.")

    # SNAP-300 gross income
    earned = sum(i.monthly_amount for i in case.income if i.kind in ("earned", "self_employment"))
    gross = sum(i.monthly_amount for i in case.income)
    gross_limit = by_size(std["gross_income_limit_130pct"], size)
    trace.append(f"gross income {gross:.2f}, limit {gross_limit}")
    if elderly_disabled:
        cites.append("SNAP-120")  # these households skip the gross test
    if not categorical:
        cites.append("SNAP-300")
    if not categorical and not elderly_disabled:
        if gross > gross_limit:
            return result("ineligible", benefit=0, why="Gross income over the 130% limit.")

    # SNAP-400 deductions
    cites.append("SNAP-400")
    income = gross
    steps = [
        ("SNAP-410 earned income 20%", earned * std["earned_income_deduction_pct"] / 100),
        ("SNAP-420 standard deduction", standard_deduction(std["standard_deduction"], size)),
        ("SNAP-430 dependent care", case.expenses.dependent_care),
        ("SNAP-440 excess medical", max(0, case.expenses.medical_elderly_disabled - std["medical_expense_threshold"])
            if elderly_disabled else 0),
        ("SNAP-450 child support paid", case.expenses.child_support_paid),
    ]
    for label, amount in steps:
        if amount:
            cites.append(label.split()[0])
            income -= amount
            trace.append(f"{label}: -{amount:.2f} -> {income:.2f}")
    income = max(0.0, income)

    if case.expenses.homeless:
        cites.append("SNAP-465")
        net = max(0.0, income - std["homeless_shelter_deduction"])
        trace.append(f"SNAP-465 homeless deduction -> net {net:.2f}")
    else:
        utility = case.expenses.utilities
        allowance = 0.0
        if utility != "none":
            value = std["utah_utility_allowances"][utility]
            if value is None:
                cites.append("SNAP-460")
                cites.append("SNAP-900")
                trace.append(f"no verified {utility} allowance for FY{year}")
                return result("pending", why="Needs a utility allowance with no verified value.")
            allowance = value
        shelter = case.expenses.rent_or_mortgage + case.expenses.property_tax_and_insurance + allowance
        excess = max(0.0, shelter - income / 2)
        if not elderly_disabled:
            excess = min(excess, std["maximum_excess_shelter_deduction"])
        if shelter:
            cites.append("SNAP-460")
        net = max(0.0, income - excess)
        trace.append(f"SNAP-460 shelter {shelter:.2f} - half of {income:.2f} = excess {excess:.2f} -> net {net:.2f}")

    # SNAP-500 net income
    net_limit = by_size(std["net_income_limit_100pct"], size)
    trace.append(f"net income {net:.2f}, limit {net_limit}")
    if not categorical:
        cites.append("SNAP-500")
        if net > net_limit:
            return result("ineligible", net=net, benefit=0, why="Net income over the 100% limit.")

    # SNAP-600 benefit
    cites.append("SNAP-600")
    contribution = math.ceil(round(net * 0.30, 4))
    benefit = int(by_size(std["maximum_allotment"], size) - contribution)
    trace.append(f"benefit {by_size(std['maximum_allotment'], size)} - {contribution} = {benefit}")
    if size <= 2:
        benefit = max(benefit, std["minimum_benefit_1_2_person"])
    elif benefit <= 0:
        return result("ineligible", net=net, benefit=0, why="Computed benefit is $0.")
    return result("eligible", net=net, benefit=benefit, why="Meets all tests.")
