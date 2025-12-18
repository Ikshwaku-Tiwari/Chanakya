import json
import random
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate
from chanakya.core.llm import get_llm
from chanakya.models.interview_state import InterviewState
from chanakya.tools.challenge_tool import get_challenge
from chanakya.models.interview import ChallengeRequest
from src.chanakya.curriculum import identify_track, get_syllabus

def conductor_node(state: InterviewState):
    stage = state.get("current_stage", "IDLE")
    applicant = state.get("applicant_data", {})
    name = applicant.get("name", "Candidate")
    
    print(f"   [Node: Conductor] Handling stage: {stage}")

    if stage == "IDLE":
        resume_text = applicant.get("resume_text", "") or applicant.get("simplicity_essay", "")
        track = identify_track(resume_text)
        applicant["track"] = track
        print(f"   [Conductor] Classified candidate as: {track}")
        response_text = f"I have loaded the file for **{name}**.\n\n**Track:** {track} 🏋️\n**Simplicity Essay:** \"{applicant.get('simplicity_essay', '')[:100]}...\"\n\nReady for **Part 1: Diagnostic**. Please chat with them. What are your notes?"
        
        return {
            "messages": [AIMessage(content=response_text)],
            "current_stage": "DIAGNOSTIC",
            "applicant_data": applicant
        }

    elif stage == "DIAGNOSTIC":
        response_text = "Notes recorded. Moving to **Part 2: The Simplicity Test**.\n\nAsk them to teach their essay topic live. Rate them 1-10."
        return {
            "messages": [AIMessage(content=response_text)],
            "current_stage": "TEACHBACK",
        }

    elif stage == "TEACHBACK":
        return {"current_stage": "GENERATE_CHALLENGE"}

    elif stage == "CHALLENGE_ACTIVE":
        response_text = "Score saved. Moving to **Final Decision**.\n\nBased on the Diagnostic, Teach-Back, and Challenge, do you **APPROVE** or **REJECT**?"
        return {
            "messages": [AIMessage(content=response_text)],
            "current_stage": "FINISH"
        }
    
    elif stage == "FINISH":
        response_text = f"Decision logged for {name}. Interview complete. Ready for next candidate."
        return {
            "messages": [AIMessage(content=response_text)],
            "current_stage": "IDLE"
        }

    return {"messages": [AIMessage(content="Error: Unknown Stage")]}

def challenge_generator_node(state: InterviewState):
    print("   [Node: Professor] Generating Unprepared Challenge from Syllabus...")
    
    applicant = state["applicant_data"]
    
    track = applicant.get("track", "General")
    
    syllabus = get_syllabus(track)
    
    difficulty = "Foundations" 
    question_pool = syllabus.get(difficulty, syllabus["Foundations"])
    
    selected_topic = random.choice(question_pool)
    
    llm = get_llm(temperature=0.7)
    socratic_prompt = f"""
    You are an expert Professor in {track}.
    The topic is: "{selected_topic}".
    
    Generate 2 'Socratic Questions' an interviewer can ask to test a candidate's FIRST PRINCIPLES understanding of this.
    1. A conceptual 'Why/How' question (Not a definition).
    2. An edge-case question.
    
    Keep it brief.
    """
    cheat_sheet = llm.invoke(socratic_prompt).content
    
    response_text = f"""
    **Part 3: The Unprepared Challenge**
    
    **Track:** {track}
    **Topic:** {selected_topic}
    
    **🕵️‍♂️ Your Cheat Sheet:**
    {cheat_sheet}
    
    Ask this now. Rate their First Principles thinking (1-10).
    """
    
    return {
        "messages": [AIMessage(content=response_text)],
        "current_stage": "CHALLENGE_ACTIVE",
        "challenge_topic": selected_topic
    }