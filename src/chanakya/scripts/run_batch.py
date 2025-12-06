import pandas as pd
import os
import sys
import time

sys.path.append(os.path.join(os.path.dirname(__file__), "../../"))

from chanakya.tools.applicant_tool import load_applicant
from chanakya.agents.filter_agent import build_filter_agent

def run_batch():
    print("🚀 STARTING BATCH RECRUITMENT DRIVE")
    print("=" * 60)
    
    csv_path = os.path.join(os.path.dirname(__file__), "../tools/mentor_applications_v4.csv")
    
    if not os.path.exists(csv_path):
        print(f"🚨 Error: CSV not found at {csv_path}")
        return

    df = pd.read_csv(csv_path)
    total_applicants = len(df)
    print(f"📊 Found {total_applicants} applications pending review.\n")

    agent_app = build_filter_agent()
    
    results = {
        "APPROVE": 0,
        "REJECT": 0,
        "ERROR": 0
    }
    #initialize batch processing for first 5 applicants.
    for index, row in df.head(5).iterrows():
        applicant_id = row['applicant_id']
        name = row['name']
        
        print(f"👉 Processing {applicant_id} ({name})...")
        
        applicant = load_applicant(applicant_id)
        
        if not applicant:
            print("   ⚠️ Error: Could not load applicant data.")
            results["ERROR"] += 1
            continue

        initial_state = {
            "applicant": applicant,
            "safety_report": None,
            "scorecard": None,
            "final_decision": None
        }
        
        try:
            final_state = agent_app.invoke(initial_state)
            decision = final_state.get("final_decision")
            
            if decision == "APPROVE":
                print(f"   ✅ APPROVED. (Score: {final_state['scorecard'].simplicity_score}/10)")
                results["APPROVE"] += 1
            else:
                if final_state.get("safety_report") and final_state["safety_report"].is_suspicious:
                     print(f"   ❌ REJECTED (AI DETECTED).")
                else:
                     print(f"   ❌ REJECTED (Low Score).")
                results["REJECT"] += 1
                
        except Exception as e:
            print(f"   🚨 Crashed: {e}")
            results["ERROR"] += 1

    print("\n" + "=" * 60)
    print("🏁 BATCH COMPLETE")
    print(f"   ✅ Approved: {results['APPROVE']}")
    print(f"   ❌ Rejected: {results['REJECT']}")
    print(f"   ⚠️ Errors:   {results['ERROR']}")
    print("=" * 60)

if __name__ == "__main__":
    run_batch()

#poetry run python src/chanakya/scripts/run_batch.py