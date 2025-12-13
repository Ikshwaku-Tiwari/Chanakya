import pandas as pd
import os
from datetime import datetime
from chanakya.models.interview import InterviewResult

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS_PATH = os.path.join(BASE_DIR, "interview_results.csv")

def save_decision(result: InterviewResult) -> str:
    print(f"   [Tool: Saving Decision] {result.decision} for {result.applicant_id}")
    try:
        new_row = {
            "applicant_id": result.applicant_id,
            "decision": result.decision,
            "notes": result.notes,
            "timestamp": datetime.now().isoformat()
        }
        if os.path.exists(RESULTS_PATH):
            df = pd.read_csv(RESULTS_PATH)
        else:
            df = pd.DataFrame(columns=new_row.keys())
            
        new_df = pd.DataFrame([new_row])
        df = pd.concat([df, new_df], ignore_index=True)
        
        df.to_csv(RESULTS_PATH, index=False)
        return f"Success: Decision for {result.applicant_id} logged."

    except Exception as e:
        return f"Error saving decision: {e}"

if __name__ == "__main__":
    print("Testing Decision Tool...")
    class MockResult:
        def __init__(self):
            self.applicant_id = "test_001"
            self.decision = "Approve"
            self.notes = "Great analogies."
            
    res = MockResult()
    status = save_decision(res)
    print(f"✅ {status}")