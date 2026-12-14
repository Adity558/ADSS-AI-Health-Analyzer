from typing import Optional

from pydantic import BaseModel, Field


class MedicalEvidence(BaseModel):
    """
    Represents the best medical evidence retrieved
    from a trusted external source such as PubMed.
    """

    # ==========================================
    # Article title
    # ==========================================

    # Title of the PubMed research article
    title: str


    # ==========================================
    # Study type
    # ==========================================

    # Research design detected from the abstract.
    #
    # Examples:
    # - Systematic Review and Meta-Analysis
    # - Systematic Review
    # - Randomized Clinical Trial
    # - Cohort Study
    # - Cross-Sectional Study
    # - Other Research Study
    study_type: Optional[str] = None


    # ==========================================
    # Evidence source
    # ==========================================

    # Source of the evidence
    source: str


    # ==========================================
    # Full abstract
    # ==========================================

    # Full PubMed abstract used internally
    # for relevance ranking.
    #
    # exclude=True prevents the complete abstract
    # from appearing in the API response.
    content: str = Field(
        exclude=True
    )


    # ==========================================
    # Summary
    # ==========================================

    # Short readable summary of the article
    summary: Optional[str] = None


    # ==========================================
    # Key findings
    # ==========================================

    # Important result / conclusion-oriented
    # findings extracted from the abstract.
    key_findings: list[str] = Field(
        default_factory=list
    )


    # ==========================================
    # PubMed URL
    # ==========================================

    # Original PubMed article URL
    url: Optional[str] = None


class TopicEvidenceResult(BaseModel):
    """
    Represents one searched medical topic
    and its best matching evidence.
    """

    # Topic searched in PubMed
    topic: str

    # Best evidence for this topic.
    # None means no sufficiently relevant
    # evidence passed the filters.
    evidence: Optional[MedicalEvidence] = None


class MedicalRetrievalResult(BaseModel):
    """
    Represents the complete medical
    evidence retrieval result.
    """

    # Evidence source
    source: str = "PubMed"

    # One result for every searched topic
    results: list[TopicEvidenceResult] = Field(
        default_factory=list
    )