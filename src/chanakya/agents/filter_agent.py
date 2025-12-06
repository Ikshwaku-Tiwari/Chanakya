from typing import Dict, TypedDict, Optional, Any
from langgraph.graph import StateGraph, END
from chanakya.models.applicant import Applicant
from chanakya.models.scorecard import Scorecard
from chanakya.models.safety import SafetyAssessment
from chanakya.agents.nodes.safety import check_safety_node
from chanakya.agents.nodes.rubric import grade_applicant_node
from chanakya.agents.edges import route_after_safety, route_after_grading

#Any for applicant to avoid double-validation issues in LangGraph if Pydantic is strict
class GraphState(TypedDict):
    applicant: Any
    safety_report: Optional[SafetyAssessment]
    scorecard: Optional[Scorecard]
    final_decision: Optional[str]

def safety_check_wrapper(state: GraphState) -> Dict:
    applicant = state["applicant"]
    result = check_safety_node(applicant)
    return {"safety_report": result}

def grade_applicant_wrapper(state: GraphState) -> Dict:
    applicant = state["applicant"]
    result = grade_applicant_node(applicant)
    return {"scorecard": result}

def finalize_rejection_node(state: GraphState) -> Dict:
    print("   [Node: Finalize] ❌ Application REJECTED.")
    return {"final_decision": "REJECT"}

def finalize_approval_node(state: GraphState) -> Dict:
    print("   [Node: Finalize] ✅ Application APPROVED for Interview.")
    return {"final_decision": "APPROVE"}

def build_filter_agent():
    workflow = StateGraph(GraphState)
    workflow.add_node("safety_check", safety_check_wrapper)
    workflow.add_node("grade_applicant", grade_applicant_wrapper)
    workflow.add_node("finalize_rejection", finalize_rejection_node)
    workflow.add_node("finalize_approval", finalize_approval_node)

    workflow.set_entry_point("safety_check")

    workflow.add_conditional_edges(
        "safety_check",
        route_after_safety,
        {
            "grade_applicant": "grade_applicant",
            "finalize_rejection": "finalize_rejection"
        }
    )

    workflow.add_conditional_edges(
        "grade_applicant",
        route_after_grading,
        {
            "finalize_approval": "finalize_approval",
            "finalize_rejection": "finalize_rejection"
        }
    )

    workflow.add_edge("finalize_approval", END)
    workflow.add_edge("finalize_rejection", END)

    return workflow.compile()

if __name__ == "__main__":
    from chanakya.tools.applicant_tool import load_applicant
    import sys

    applicant = load_applicant("app_001")
    
    if not applicant:
        print("🚨 Error: Could not load app_001. Check your CSV.")
        sys.exit()

    print(f"\n🚀 Starting Filter Agent for: {applicant.name}...")
    print("-" * 50)
    initial_state = {
        "applicant": applicant,
        "safety_report": None,
        "scorecard": None,
        "final_decision": None
    }
    
    app = build_filter_agent()
    final_state = app.invoke(initial_state)
    
    print("-" * 50)
    print(f"🏁 FINAL VERDICT: {final_state.get('final_decision')}")