import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "../../"))

from langchain_core.messages import HumanMessage
from chanakya.tools.applicant_tool import load_applicant
from chanakya.agents.copilot_agent import build_copilot_graph

def run_interactive_session():
    print("\n🎙️  CHANAKYA LIVE INTERVIEW CO-PILOT")
    print("=======================================")

    applicant_id = input("Enter Applicant ID to interview (e.g. app_001): ").strip()
    
    print(f"... Fetching file for {applicant_id} ...")
    applicant = load_applicant(applicant_id)
    
    if not applicant:
        print(f"❌ Error: Applicant {applicant_id} not found in database.")
        return

    print(f"✅ Loaded: {applicant.name} ({applicant.degree})")
    print(f"   Subject Focus: {applicant.subjects}")
    print("---------------------------------------\n")

    state = {
        "messages": [],
        "applicant_id": applicant.applicant_id,
        "applicant_data": applicant.model_dump(),
        "current_stage": "IDLE",
        "diagnostic_notes": None,
        "teachback_score": None,
        "challenge_topic": None,
        "challenge_score": None,
        "final_decision": None
    }

    bot = build_copilot_graph()

    print("🤖 Chanakya: System Online. I am ready. Type 'quit' to exit.\n")
    
    user_input = "Start the interview."
    
    while True:
        if user_input:
            state["messages"] = [HumanMessage(content=user_input)]
        
        result = bot.invoke(state)
        
        last_message = result["messages"][-1]
        print(f"🤖 Chanakya: {last_message.content}\n")
        
        state = result
        
        if state["current_stage"] == "FINISH" and "Decision logged" in last_message.content:
            print("✅ Interview Session Closed.")
            break

        user_input = input("👤 You: ")
        if user_input.lower() in ["quit", "exit"]:
            break

if __name__ == "__main__":
    run_interactive_session()
    
### poetry run python src/chanakya/scripts/run_copilot.py