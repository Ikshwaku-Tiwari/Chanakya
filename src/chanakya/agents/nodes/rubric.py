from langchain_core.prompts import ChatPromptTemplate
from chanakya.core.llm import get_llm
from chanakya.models.scorecard import Scorecard
from chanakya.models.applicant import Applicant


RUBRIC_PROMPT = """
You are the Recruitment Lead for Trkshee.
Your job is to grade a mentor applicant based on two essays.

**YOUR VALUES:**
1.  **Simplicity (Highest Priority):** We want mentors who use *analogies* (e.g. "Voltage is like water pressure"). We HATE jargon.
2.  **First Principles:** We want mentors who derive knowledge, not memorize it.

**THE APPLICANT:**
Name: {name}
Degree: {degree}
Simplicity Essay: "{simplicity_essay}"
Motivation Essay: "{motivation_essay}"

**GRADING INSTRUCTIONS:**
1.  **Simplicity Score (1-10):**
    * **9-10:** Uses a vivid, physical analogy. Explains *why*, not just *what*.
    * **5-6:** Correct but boring/textbook definition.
    * **1-4:** Heavy academic jargon, confusing, or wrong.
2.  **Alignment Score (1-10):**
    * **9-10:** Explicitly critiques "rote memorization" or mentions "mental models."
    * **1-4:** Generic "I want to help" or focuses on their own prestige/money.

**DECISION LOGIC:**
* If Simplicity >= 7 AND Alignment >= 7 -> **PROCEED**
* Otherwise -> **REJECT**
"""

def grade_applicant_node(applicant: Applicant) -> Scorecard:
    print(f"   [Node: Grade Applicant] Analyzing {applicant.name}...")
    
    llm = get_llm(temperature=0)
    
    grader_llm = llm.with_structured_output(Scorecard)

    prompt_template = ChatPromptTemplate.from_template(RUBRIC_PROMPT)
    messages = prompt_template.format_messages(
        name=applicant.name,
        degree=applicant.degree,
        simplicity_essay=applicant.simplicity_essay,
        motivation_essay=applicant.motivation_essay
    )
    
    result = grader_llm.invoke(messages)
    
    result.applicant_id = applicant.applicant_id
    
    return result

if __name__ == "__main__":
    from chanakya.models.applicant import Applicant
    
    star_applicant = Applicant(
        applicant_id="test_001",
        name="Rohan (Star)",
        degree="B.Tech",
        cgpa=8.5,
        subjects=["Physics"],
        simplicity_essay="Imagine voltage like water pressure in a pipe...",
        motivation_essay="I hate how schools force students to memorize formulas..."
    )
    
    print("🧪 Testing Rubric Node with a STAR candidate...")
    scorecard = grade_applicant_node(star_applicant)
    print(f"   Decision: {scorecard.decision}")
    print(f"   Simplicity: {scorecard.simplicity_score}/10")
    print(f"   Reasoning: {scorecard.simplicity_analysis}")