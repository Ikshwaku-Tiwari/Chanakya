import pandas as pd
import os
import random
from chanakya.models.interview import ChallengeRequest, ChallengeOutput

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "challenge_bank.csv")

def get_challenge(request: ChallengeRequest) -> ChallengeOutput:
    try:
        if not os.path.exists(CSV_PATH):
            return ChallengeOutput(topic="Explain a complex topic of your choice.", subject_category="Fallback")

        df = pd.read_csv(CSV_PATH)
        domain_definitions = {
            "Programming": [
                "code", "soft", "dev", "algo", "struct", "web", "app", "net", 
                "cyber", "sec", "cloud", "ios", "android", "game", "stack", "script"
            ],
            "Technology": [
                "tech", "it", "info", "sys", "net", "iot", "hard", "robot", "auto"
            ],
            "Data Science": [
                "data", "learn", "ai", "neural", "stat", "analy", "vis", "big", "mine", "gpt", "llm"
            ],
            "Physics": [
                "phys", "mech", "elec", "therm", "astro", "optics", "aero", "civil", 
                "eng", "quant", "relat", "grav", "nuc"
            ],
            "Math": [
                "math", "calc", "alg", "geom", "topol", "logic", "num", "discret"
            ],
            "Chemistry": [
                "chem", "mat", "poly", "org", "inorg", "react"
            ],
            "Biology": [
                "bio", "gen", "cell", "eco", "med", "pharm", "zoo", "bot", "neur"
            ],
            "English Literature": [
                "lit", "eng", "writ", "poet", "author", "journ", "human", "art", "lang"
            ],
            "History": [
                "hist", "arch", "anc", "mod", "civ", "war", "pol"
            ],
            "Philosophy": [
                "phil", "ethic", "meta", "epis", "exist"
            ],
            "Economics": [
                "econ", "fin", "bus", "mark", "acc", "comm", "trade", "bank", "corp"
            ]
        }

        topic_map = {}
        for category, keywords in domain_definitions.items():
            for k in keywords:
                topic_map[k] = category

        subjects_lower = [s.lower() for s in request.subjects]
        matches = pd.DataFrame()
        matches = df[df['subject'].str.lower().isin(subjects_lower)]
        
        if matches.empty:
            target_category = None
            for subj in subjects_lower:
                for keyword, category in topic_map.items():
                    if keyword in subj:
                        target_category = category
                        break
                if target_category: break

            if target_category:
                matches = df[df['subject'] == target_category]
                
                if matches.empty:
                    if target_category in ["Physics", "Chemistry", "Biology", "Math"]:
                         matches = df[df['subject'].isin(["Physics", "Science"])]
        if matches.empty:
            selected = df.sample(1).iloc[0] 
            category_label = f"Random ({selected['subject']})"
        else:
            selected = matches.sample(1).iloc[0]
            category_label = selected['subject']

        return ChallengeOutput(
            topic=selected['challenge_topic'],
            subject_category=category_label
        )

    except Exception as e:
        print(f"Error fetching challenge: {e}")
        return ChallengeOutput(topic="Explain a foundational concept in your field.", subject_category="Generic")

if __name__ == "__main__":
    print("Testing Challenge Tool...")
    req = ChallengeRequest(subjects=["Cybersecurity", "Network Admin"]) 
    result = get_challenge(req)
    print(f"✅ Generated: {result.topic} ({result.subject_category})")