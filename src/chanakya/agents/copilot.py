import operator
import re 
from typing import Annotated, List, Dict, Any, Optional, TypedDict
from langchain_core.messages import BaseMessage, AIMessage, SystemMessage

from langgraph.graph import StateGraph, END

from chanakya.core.llm import get_llm
from chanakya.tools.applicant_tool import load_applicant
from chanakya.tools.challenge_tool import get_challenge
from chanakya.tools.decision_tool import save_decision

from chanakya.models.interview import ChallengeRequest, InterviewResult

class InterviewState(TypedDict):
    messages: Annotated[List[BaseMessage], operator.add]
    applicant_id: str
    applicant_data: Dict[str, Any]
    current_stage: str 
    
    diagnostic_notes: Optional[str]
    teachback_score: Optional[int]
    challenge_topic: Optional[str]
    challenge_score: Optional[int]


def conductor_node(state: InterviewState):
    stage = state.get("current_stage", "IDLE")
    messages = state.get("messages", [])
    last_user_msg = messages[-1].content if messages else ""
    
    print(f"   [Node: Conductor] Stage: {stage} | Input: {last_user_msg[:50]}...")

    if stage == "IDLE":
        match = re.search(r"app_\d+", last_user_msg)
        
        if match:
            app_id = match.group(0)
        else:
            app_id = last_user_msg.strip()
            
        applicant = load_applicant(app_id)
        
        if not applicant:
            return {
                "messages": [AIMessage(content=f"❌ Could not find applicant '{app_id}'. Please check the ID.")],
                "current_stage": "IDLE"
            }
        
        app_data = applicant.model_dump()
        
        response = (
            f"📂 **File Loaded:** {app_data['name']} ({app_data['degree']})\n"
            f"📝 **Simplicity Essay:** \"{app_data['simplicity_essay'][:100]}...\"\n\n"
            f"Ready for **Part 1: Diagnostic**. Please chat with them. What are your notes?"
        )
        return {
            "messages": [AIMessage(content=response)],
            "current_stage": "DIAGNOSTIC",
            "applicant_id": app_id,
            "applicant_data": app_data
        }

    elif stage == "DIAGNOSTIC":
        return {
            "messages": [AIMessage(content="✅ Notes recorded. Moving to **Part 2: The Simplicity Test**.\n\nAsk them to teach their essay topic live. Rate them 1-10.")],
            "current_stage": "TEACHBACK",
            "diagnostic_notes": last_user_msg
        }

    elif stage == "TEACHBACK":
        try:
            score = int(''.join(filter(str.isdigit, last_user_msg)))
        except:
            score = 0
            
        return {
            "teachback_score": score,
            "current_stage": "GENERATE_CHALLENGE"
        }

    elif stage == "CHALLENGE_ACTIVE":
        try:
            current_score = int(''.join(filter(str.isdigit, last_user_msg)))
        except:
            current_score = 0
            
        teachback_score = state.get("teachback_score", 0)
        total_score = teachback_score + current_score
        recommendation = "APPROVE" if total_score >= 12 else "REJECT"
        
        response_text = (
            f"📊 **Scorecard:**\n"
            f"* Teach-Back: {teachback_score}/10\n"
            f"* Challenge: {current_score}/10\n"
            f"* **Total: {total_score}/20**\n\n"
            f"💡 **AI Suggestion:** based on scores, I recommend you **{recommendation}** this candidate.\n\n"
            f"What is your final decision? (Type 'Approve' or 'Reject')"
        )

        return {
            "messages": [AIMessage(content=response_text)],
            "current_stage": "FINISH",
            "challenge_score": current_score
        }

    elif stage == "FINISH":
        decision = "Approve" if "approve" in last_user_msg.lower() else "Reject"
        
        result_obj = InterviewResult(
            applicant_id=state["applicant_id"],
            decision=decision,
            notes=f"Diag: {state.get('diagnostic_notes')} | TB: {state.get('teachback_score')} | CH: {state.get('challenge_score')}"
        )
        save_result = save_decision(result_obj)
        
        return {
            "messages": [AIMessage(content=f"💾 {save_result}\n\nInterview complete. Ready for next candidate ID.")],
            "current_stage": "IDLE",
            "final_decision": decision
        }

    return {"messages": [AIMessage(content="⚠️ Error: Unknown Stage")]}

def professor_node(state: InterviewState):
    print("   [Node: Professor] Generating Challenge...")
    
    applicant = state["applicant_data"]
    subjects = applicant.get("subjects", [])
    
    req = ChallengeRequest(subjects=subjects)
    challenge = get_challenge(req)
    
    response = (
        f"**Part 3: The Unprepared Challenge**\n\n"
        f"🎯 **Topic:** {challenge.topic}\n"
        f"*(Category: {challenge.subject_category})*\n\n"
        f"Ask this now. Rate their First Principles thinking (1-10)."
    )
    
    return {
        "messages": [AIMessage(content=response)],
        "current_stage": "CHALLENGE_ACTIVE",
        "challenge_topic": challenge.topic
    }

def build_copilot_graph():
    workflow = StateGraph(InterviewState)
    
    workflow.add_node("conductor", conductor_node)
    workflow.add_node("professor", professor_node)
    
    workflow.set_entry_point("conductor")
    
    def route(state):
        if state["current_stage"] == "GENERATE_CHALLENGE":
            return "professor"
        return END
        
    workflow.add_conditional_edges(
        "conductor",
        route,
        {
            "professor": "professor",
            END: END
        }
    )
    
    workflow.add_edge("professor", END)
    
    return workflow.compile()