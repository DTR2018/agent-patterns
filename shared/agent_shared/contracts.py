"""Shared contracts for every pattern. Validate at each boundary; fail loudly.

The task: decide a Utah SNAP application under the policy manual in
shared/data/policy-manual/ (federal rules for FY2025-FY2027, Utah options).
All cases are synthetic.
"""
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class Member(BaseModel):
    """One person in the SNAP household (people who buy and prepare food together)."""

    member_id: str
    age: int = Field(ge=0)
    relationship: str  # to the applicant: "self", "spouse", "child", ...
    disabled: bool = False  # meets the SNAP definition of disabled (SNAP-120)
    receives_ssi: bool = False
    receives_fep: bool = False  # Utah's TANF cash program (Family Employment Program)
    pregnant: bool = False
    unfit_for_work: bool = False  # medically certified as physically or mentally unfit
    veteran: bool = False
    work_hours_per_month: float = Field(default=0, ge=0)  # work or qualifying activities
    abawd_months_used: int = Field(default=0, ge=0)  # countable time-limit months in the current 36


class IncomeItem(BaseModel):
    member_id: str
    kind: Literal["earned", "self_employment", "unearned"]
    source: str  # "wages", "social security", "unemployment", ...
    monthly_amount: float = Field(ge=0)


class Resource(BaseModel):
    kind: Literal["cash", "checking", "savings", "retirement", "other"]
    amount: float = Field(ge=0)


class Expenses(BaseModel):
    rent_or_mortgage: float = Field(default=0, ge=0)
    property_tax_and_insurance: float = Field(default=0, ge=0)
    # Which utility costs the household pays separately from rent (SNAP-460).
    utilities: Literal["heating_cooling", "other_utilities", "phone_only", "none"] = "none"
    dependent_care: float = Field(default=0, ge=0)
    child_support_paid: float = Field(default=0, ge=0)  # legally owed, paid outside the household
    medical_elderly_disabled: float = Field(default=0, ge=0)  # unreimbursed, for members 60+ or disabled
    homeless: bool = False


class ApplicantCase(BaseModel):
    case_id: str
    application_date: date  # decides the fiscal year and which rules apply (SNAP-110)
    state: str
    county: str = ""
    members: list[Member] = Field(min_length=1)
    income: list[IncomeItem] = []
    resources: list[Resource] = []
    expenses: Expenses = Expenses()
    documents_provided: list[str] = []  # see SNAP-700 for the names
    notes: str = ""

    @property
    def household_size(self) -> int:
        return len(self.members)


class Determination(BaseModel):
    decision: Literal["eligible", "ineligible", "pending"]
    fiscal_year: int | None = None  # 2025, 2026 or 2027
    net_income: float | None = None  # monthly, after deductions; None when not computed
    monthly_benefit: int | None = None  # whole dollars; 0 when ineligible, None when pending
    rule_citations: list[str]  # policy section IDs, for example "SNAP-300"
    missing_evidence: list[str]
    confidence: float = Field(ge=0, le=1)
    needs_human_review: bool
    explanation: str = ""


class Failure(BaseModel):
    status: Literal["failed"] = "failed"
    reason: str
