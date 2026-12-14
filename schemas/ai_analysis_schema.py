from pydantic import BaseModel, Field

class AIAnalysisResult(BaseModel):

    #AI-generated summary of the medical report
    summary: str

    #important patterns/notable points identified by ai
    observations: list[str] = Field(
        default_factory=list
    )

    #main health related topics found in the report
    relevant_topics: list[str] = Field(
        default_factory=list
    )

    #areas that may deserve professional followup
    follow_up_points: list[str] = Field(
        default_factory=list
    )

    #safety concerns detected from the report
    safety_flags: list[str] = Field(
        default_factory=list
    )

