from typing import Optional
from pydantic import BaseModel, Field

class ADSSResult(BaseModel):
    score: Optional[float] = None
    severity: Optional[str] = None
    source: str = "reported"

class ADSSAnalysis(BaseModel):
    anxiety: ADSSResult
    depression: ADSSResult
    stress: ADSSResult
    
class MedicalReportAnalysis(BaseModel):
    document_type: str = "medical report"
    
    adss: Optional[ADSSAnalysis] = None

    symptoms: list[str] = Field(
        default_factory=list
    )

    findings: list[str] = Field(
        default_factory=list
    )

    doctor_advice: list[str] = Field(
        default_factory=list
    )

    follow_up: Optional[str] = None

    other_issues: list[str] = Field(
        default_factory=list
    )