from pydantic import BaseModel, Field
from typing import Literal, List

class Scorecard(BaseModel):
    applicant_id: str = Field(..., description="The ID of the applicant being graded")
    simplicity_score: int = Field(
        ..., 
        ge=1, le=10, 
        description="1-10 Score. 10=Crystal clear analogy. 1=Pure jargon."
    )
    simplicity_analysis: str = Field(..., description="Why did you give this score? Quote specific examples.")
    alignment_score: int = Field(
        ..., 
        ge=1, le=10, 
        description="1-10 Score. 10=Hates rote memorization. 1=Just wants money/credentials."
    )
    alignment_analysis: str = Field(..., description="Analysis of their motivation and values.")
    decision: Literal["PROCEED", "REJECT"] = Field(
        ..., 
        description="PROCEED if both scores are >= 7. Otherwise REJECT."
    )