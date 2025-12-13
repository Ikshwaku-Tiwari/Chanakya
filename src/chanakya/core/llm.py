import os
import logging
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential
from chanakya.core.exceptions import LLMGenerationError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

def get_llm(temperature: float = 0.0):
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        logger.error("GOOGLE_API_KEY not found in environment variables.")
        raise ValueError("Missing GOOGLE_API_KEY. Please check your .env file.")

    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=temperature,
            max_output_tokens=2048,
            convert_system_message_to_human=True
        )
        return llm
    except Exception as e:
        logger.error(f"Failed to initialize Gemini LLM: {e}")
        raise e


@retry(
    stop=stop_after_attempt(3),            
    wait=wait_exponential(multiplier=1, min=4, max=10),
    reraise=True
)
def safe_invoke(llm, prompt: str):
    try:
        return llm.invoke(prompt)
    except Exception as e:
        logger.warning(f"LLM Call failed: {e}. Retrying...")
        raise LLMGenerationError(f"Gemini API failure: {str(e)}")

if __name__ == "__main__":
    print("🧠 Testing Resilient Neural Link...")
    try:
        bot = get_llm()
        response = safe_invoke(bot, "Hello Chanakya. Confirm system status.")
        print(f"✅ SUCCESS. Agent Replied:\n{response.content}")
    except Exception as e:
        print(f"❌ FAILURE. Error: {e}")