from typing import Literal
from chanakya.models.state import GraphState

NODE_RUBRIC = "grade_applicant"
NODE_REJECT = "finalize_rejection"
NODE_APPROVE = "finalize_approval"

def route_after_safety(state: GraphState) -> Literal["grade_applicant", "finalize_rejection"]:
    print("   [Edge: Safety Router] Checking results...")
    
    report = state.get("safety_report")
    
    if not report:
        print("   🚨 Error: No safety report found.")
        return NODE_REJECT
        
    if report.is_suspicious:
        print(f"   🛑 STOP. AI Detected (Confidence: {report.confidence_score}). Routing to Rejection.")
        return NODE_REJECT
    
    print("   ✅ Safety Check Passed. Routing to Grader.")
    return NODE_RUBRIC

def route_after_grading(state: GraphState) -> Literal["finalize_approval", "finalize_rejection"]:
    print("   [Edge: Grading Router] Checking scorecard...")
    
    scorecard = state.get("scorecard")
    
    if not scorecard:
        return NODE_REJECT
        
    if scorecard.decision == "PROCEED":
        print(f"   🎉 High Score detected. Routing to Approval/Next Steps.")
        return NODE_APPROVE
    else:
        print(f"   📉 Low Score detected. Routing to Rejection.")
        return NODE_REJECT