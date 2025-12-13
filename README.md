# 🐘 Chanakya: AI Technical Recruiter Agent

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green?logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31-red?logo=streamlit)
![LangGraph](https://img.shields.io/badge/LangGraph-0.0.1-orange)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue?logo=docker)

**Chanakya** is an autonomous AI agent designed to conduct Level 1 Technical Interviews. Unlike standard chatbots, Chanakya uses a cognitive architecture (LangGraph) to actively steer the conversation, assess candidate depth using the Feynman Technique, and make data-driven hiring recommendations.

🔗 **[Live Demo](https://chanakya-agent.streamlit.app/)**

---

## 🧠 Core Features

- **Autonmous Interview Flow:** The agent manages state transitions (Introduction → Diagnostic → Teach-Back → Challenge → Decision) without human intervention.
- **The Feynman Test:** Evaluates candidates not just on keywords, but on their ability to explain complex concepts simply.
- **Adaptive Challenge:** Dynamically generates technical questions based on the candidate's previous answers.
- **Recruiter Dashboard:** A live UI for hiring managers to monitor interviews, view candidate profiles, and receive final Hire/Reject recommendations.
- **Resilience:** Handles interruptions, off-topic digressions, and database disconnects automatically.

---

## 🏗️ Architecture

Chanakya follows a **Controller-Agent** architecture using a directed cyclic graph.

- **Brain (Backend):** FastAPI + LangGraph (Hosted on Render)
- **Interface (Frontend):** Streamlit (Hosted on Streamlit Cloud)
- **Memory (Database):** PostgreSQL (Hosted on Neon)
- **Intelligence:** Google Gemini Pro / OpenAI GPT-4

### The Interview Graph

The agent moves through distinct nodes based on the conversation state:

1.  **Start:** Load Candidate Profile.
2.  **Diagnostic:** Analyze "Simplicity Essay."
3.  **Teach-Back:** Ask candidate to explain a core concept.
4.  **Rubric Check:** Score the explanation (1-10).
5.  **Challenge:** If score > 5, pose a harder edge-case question.
6.  **Decision:** Aggregate scores and generate a Hire/Reject verdict.

---

## 🚀 Local Installation

### Prerequisites

- Docker & Docker Compose
- Python 3.11+
- OpenAI or Gemini API Key

### 1. Clone the Repository

```bash
git clone [https://github.com/Ikshwaku-Tiwari/Chanakya.git](https://github.com/Ikshwaku-Tiwari/Chanakya.git)
cd Chanakya
```
