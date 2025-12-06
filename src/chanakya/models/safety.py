from pydantic import BaseModel, Field

class SafetyAssessment(BaseModel):
    applicant_id: str = Field(..., description="The ID of the applicant")
    
    is_suspicious: bool = Field(
        ..., 
        description="True if the text shows strong signs of being AI-generated (generic, repetitive, hallucinations)."
    )
    
    confidence_score: float = Field(
        ..., 
        ge=0.0, le=1.0, 
        description="0.0 = Definitely Human. 1.0 = Definitely AI."
    )
    
    analysis: str = Field(..., description="Specific phrases or patterns that flagged this as AI or Human.")