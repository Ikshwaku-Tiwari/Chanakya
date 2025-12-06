import pandas as pd
import os
import ast
from typing import Optional
from chanakya.models.applicant import Applicant

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "mentor_applications_v4.csv")

def load_applicant(applicant_id: str) -> Optional[Applicant]:
    try:
        if not os.path.exists(CSV_PATH):
            print(f"🚨 Error: Database file not found at {CSV_PATH}")
            return None
        df = pd.read_csv(CSV_PATH)
        app_row = df[df['applicant_id'] == applicant_id.strip()]
        
        if app_row.empty:
            return None
            
        data = app_row.iloc[0].to_dict()
        
        # Safe Parsing of Complex Fields
        # CSVs store lists as strings like "['Math', 'Physics']". 
        # We need to convert that back into a real Python list.
        subjects_list = []
        try:
            subjects_list = ast.literal_eval(data.get("subjects", "[]"))
        except:
            # Fallback if the data is messy/corrupted
            subjects_list = [str(data.get("subjects", ""))]

        # Validation & Return
        # We feed the raw data into our Pydantic model.
        # If the data is bad (e.g. GPA is "A+" instead of 9.0), this line will crash safely here,
        # preventing the Agent from hallucinating later.
        return Applicant(
            applicant_id=data["applicant_id"],
            name=data["name"],
            degree=data["degree"],
            cgpa=float(data["cgpa"]),
            subjects=subjects_list,
            simplicity_essay=data["challenge_essay"],
            motivation_essay=data.get("motivation_essay", ""),
            linkedin_url=data.get("linkedInUrl"),
            cv_url=data.get("cvUrl")
        )

    except Exception as e:
        print(f"Error loading applicant: {e}")
        return None

if __name__ == "__main__":
    print("🔍 Testing Applicant Tool...")
    app = load_applicant("app_001")
    
    if app:
        print(f"✅ Success! Loaded: {app.name}")
        print(f"   Degree: {app.degree}")
        print(f"   Subjects: {app.subjects} (Type: {type(app.subjects)})")
    else:
        print("❌ Applicant not found. Did you move the CSV file?")