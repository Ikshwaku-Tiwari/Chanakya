from langgraph.graph import StateGraph, END
from chanakya.models.interview_state import InterviewState
from chanakya.agents.nodes.copilot_nodes import conductor_node, challenge_generator_node

def route_copilot(state: InterviewState):
    stage = state.get("current_stage")
    
    if stage == "GENERATE_CHALLENGE":
        return "professor"
    elif stage == "FINISH":
        return END
    else:
        return END 

def build_copilot_graph():
    workflow = StateGraph(InterviewState)
    
    workflow.add_node("conductor", conductor_node)
    workflow.add_node("professor", challenge_generator_node)
    
    workflow.set_entry_point("conductor")
    
    workflow.add_conditional_edges(
        "conductor",
        route_copilot,
        {
            "professor": "professor",
            END: END
        }
    )
    
    workflow.add_edge("professor", END)
    
    return workflow.compile()