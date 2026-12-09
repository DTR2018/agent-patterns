"""Shared contracts for every pattern. Validate at each boundary; fail loudly."""
from typing import Literal
from pydantic import BaseModel, Field


class ApplicantCase(BaseModel):
    case_id: str
    household_size: int = Field(ge=1)
    monthly_income: float | None = Field(default=None, ge=0)
    state: str
    notes: str = ""


class Determination(BaseModel):
    decision: Literal["eligible", "ineligible", "pending"]
    rule_citations: list[str]
    missing_evidence: list[str]
    confidence: float = Field(ge=0, le=1)
    needs_human_review: bool
    explanation: str = ""


class Failure(BaseModel):
    status: Literal["failed"] = "failed"
    reason: str
