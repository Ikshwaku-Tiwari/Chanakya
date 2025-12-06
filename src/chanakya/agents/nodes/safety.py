from langchain_core.prompts import ChatPromptTemplate
from chanakya.core.llm import get_llm
from chanakya.models.safety import SafetyAssessment
from chanakya.models.applicant import Applicant

SAFETY_PROMPT = """
You are an AI Forensics Expert for Trkshee.
Your job is to screen mentor applications for AI-generated text.

**THE APPLICANT:**
Name: {name}
Essays:
"{simplicity_essay}"
"{motivation_essay}"

**DETECTION RUBRIC:**
1.  **Look for "AI Voice":** Words like "delve," "tapestry," "crucial," "landscape," "foster."
2.  **Look for Structure:** Perfectly balanced paragraphs, generic summaries ("In conclusion"), lack of personal anecdotes.
3.  **Look for "Hallucinations":** Claims that sound real but are vague (e.g. "I have extensive experience in [Subject]" without naming a company).

**HUMAN SIGNALS:**
* Typos, slang, specific weird anecdotes, strong opinions, uneven sentence structure.

Analyze the text and determine if it is likely AI-generated.
"""

def check_safety_node(applicant: Applicant) -> SafetyAssessment:
    print(f"   [Node: Safety Check] Scanning {applicant.name}...")
    
    llm = get_llm(temperature=0)
    detector = llm.with_structured_output(SafetyAssessment)
    
    prompt = ChatPromptTemplate.from_template(SAFETY_PROMPT)
    messages = prompt.format_messages(
        name=applicant.name,
        simplicity_essay=applicant.simplicity_essay,
        motivation_essay=applicant.motivation_essay
    )
    
    result = detector.invoke(messages)
    result.applicant_id = applicant.applicant_id
    
    return result

if __name__ == "__main__":
    from chanakya.models.applicant import Applicant
    
    bot_applicant = Applicant(
        applicant_id="bot_001",
        name="GPT-4 User",
        degree="B.Tech",
        cgpa=9.0,
        subjects=["History"],
        simplicity_essay="In the landscape of historical analysis, it is crucial to delve into the multifaceted factors...",
        motivation_essay="I am passionate about fostering a collaborative learning environment to optimize student outcomes."
    )
    
    print("🧪 Testing Safety Node with a BOT candidate...")
    report = check_safety_node(bot_applicant)
    print(f"   Suspicious: {report.is_suspicious}")
    print(f"   Confidence: {report.confidence_score}")
    print(f"   Analysis: {report.analysis}")