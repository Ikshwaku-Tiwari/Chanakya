from pydantic import BaseModel, Field
from typing import List, Optional

class Applicant(BaseModel):
    applicant_id: str = Field(..., description="Unique ID of the applicant (e.g., app_001)")
    name: str = Field(..., description="Full name of the applicant")
    degree: str = Field(..., description="Highest degree earned")
    cgpa: float = Field(..., description="CGPA on a 10.0 scale")
    subjects: List[str] = Field(..., description="List of subjects the applicant wants to teach")
    simplicity_essay: str = Field(..., description="The 'Simplicity Challenge' essay text")
    motivation_essay: Optional[str] = Field(None, description="The 'Statement of Purpose' essay text")
    linkedin_url: Optional[str] = None
    cv_url: Optional[str] = None