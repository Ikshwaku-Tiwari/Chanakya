from typing import TypedDict, Optional
from chanakya.models.applicant import Applicant
from chanakya.models.scorecard import Scorecard
from chanakya.models.safety import SafetyAssessment

class GraphState(TypedDict):
    applicant: Applicant
    
    safety_report: Optional[SafetyAssessment]
    
    scorecard: Optional[Scorecard]

    final_decision: Optional[str] 