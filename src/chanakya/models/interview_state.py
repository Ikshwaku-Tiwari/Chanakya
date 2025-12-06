import operator
from typing import TypedDict, List, Annotated, Dict, Any, Optional
from langchain_core.messages import BaseMessage

class InterviewState(TypedDict):
    messages: Annotated[List[BaseMessage], operator.add]
    
    applicant_id: str
    applicant_data: Dict[str, Any]
    
    current_stage: str 
    
    diagnostic_notes: Optional[str]
    teachback_score: Optional[int]
    challenge_topic: Optional[str]
    challenge_score: Optional[int]
    final_decision: Optional[str]