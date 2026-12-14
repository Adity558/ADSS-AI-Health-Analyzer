from typing import Optional

from pydantic import BaseModel, Field


class EvidenceSynthesisItem(BaseModel):
    """
    Represents the relationship between
    one finding from the medical report
    and relevant external medical evidence.

    This is an interpretation layer only.
    It does not make a diagnosis or replace
    the doctor's assessment.
    """

    # ==========================================
    # Topic
    # ==========================================

    # Canonical retrieval topic.
    #
    # Examples:
    # Anxiety
    # Depression
    # Sleep difficulties
    # Academic stress
    topic: str


    # ==========================================
    # Report context
    # ==========================================

    # Relevant information documented in
    # the medical report.
    #
    # Example:
    # "The report documents difficulty falling
    # asleep and sleep difficulties."
    report_context: str


    # ==========================================
    # Evidence interpretation
    # ==========================================

    # Short explanation of what the selected
    # research evidence reports in relation
    # to this topic.
    #
    # This must not claim that the research
    # proves causation for the individual.
    evidence_interpretation: str


    # ==========================================
    # Relationship
    # ==========================================

    # Describes how the retrieved evidence
    # relates to the report context.
    #
    # Examples:
    # supportive
    # related
    # limited
    relationship: str


    # ==========================================
    # Study type
    # ==========================================

    # Research design of the selected article.
    study_type: Optional[str] = None


    # ==========================================
    # Evidence source
    # ==========================================

    source: str = "PubMed"


    # ==========================================
    # Article title
    # ==========================================

    article_title: Optional[str] = None


    # ==========================================
    # Article URL
    # ==========================================

    article_url: Optional[str] = None


class EvidenceSynthesisResult(BaseModel):
    """
    Complete evidence synthesis produced
    for the analyzed medical report.
    """

    results: list[EvidenceSynthesisItem] = Field(
        default_factory=list
    )