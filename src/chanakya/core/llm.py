import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

def get_llm(temperature: float = 0.0):
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        logger.error("GOOGLE_API_KEY not found. Did you create the .env file?")
        raise ValueError("Missing GOOGLE_API_KEY.")

    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=temperature
        )
        return llm
    except Exception as e:
        logger.error(f"Failed to connect to Gemini: {e}")
        raise e

if __name__ == "__main__":
    print("🧠 Testing connection to Gemini...")
    try:
        bot = get_llm()
        response = bot.invoke("Hello Chanakya. Are you online?")
        print(f"✅ SUCCESS. Agent Replied:\n{response.content}")
    except Exception as e:
        print(f"❌ FAILURE. Error: {e}")