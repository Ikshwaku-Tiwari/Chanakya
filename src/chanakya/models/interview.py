from pydantic import BaseModel, Field
from typing import List, Literal

class ChallengeRequest(BaseModel):
    subjects: List[str] = Field(..., description="List of subjects the candidate specializes in (e.g., ['Physics', 'Math'])")

class ChallengeOutput(BaseModel):
    topic: str = Field(..., description="The specific question/challenge to ask the candidate")
    subject_category: str = Field(..., description="The category this challenge belongs to")

class InterviewResult(BaseModel):
    applicant_id: str = Field(..., description="ID of the applicant")
    decision: Literal["Approve", "Reject"] = Field(..., description="Final hiring decision")
    notes: str = Field(..., description="Summary of the interview notes and scores")