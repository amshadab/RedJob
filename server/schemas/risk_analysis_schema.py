
from typing import Literal

from pydantic import BaseModel, Field


class FindingSchema(BaseModel):

    reason: str

    evidence: str

    severity: Literal["Low", "Medium", "High"]


class RiskAnalysisSchema(BaseModel):

    risk_level: Literal[
        "Low Risk",
        "Medium Risk",
        "High Risk",
        "Insufficient Information"
    ]

    risk_percentage: int | None = Field(
        default=None,
        ge=0,
        le=100,
        description="AI-estimated risk score from 0 to 100. Null when evidence is insufficient."
    )

    findings: list[FindingSchema] = Field(
        default_factory=list
    )

    recommendation: str

    limitations: list[str] = Field(
        default_factory=list
    )
