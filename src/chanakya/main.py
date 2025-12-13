from sqlalchemy.orm import Session
from fastapi import Depends
from src.chanakya.database import get_db
from src.chanakya import crud
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from chanakya.agents.copilot import build_copilot_graph
from langchain_core.messages import HumanMessage, AIMessage

from chanakya.core.exceptions import ChanakyaError, SessionNotFoundError
from src.chanakya.database import engine, Base
from src.chanakya.models.chat import ChatMessage

import re
from src.chanakya.tools.applicant_tool import load_applicant

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Chanakya", description="AI Interviewer Agent")

app = FastAPI(
    title="Agent Chanakya API",
    description="The Recruitment Engine Backend for Trkshee",
    version="0.1.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(SessionNotFoundError)
async def session_not_found_handler(request: Request, exc: SessionNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"error": "Session Not Found", "message": str(exc)},
    )

@app.exception_handler(ChanakyaError)
async def chanakya_exception_handler(request: Request, exc: ChanakyaError):
    return JSONResponse(
        status_code=400,
        content={"error": "Agent Error", "message": str(exc)},
    )

@app.exception_handler(500)
async def internal_exception_handler(request: Request, exc: Exception):
    print(f"🔥 CRITICAL ERROR: {exc}") 
    return JSONResponse(
        status_code=500,
        content={"error": "Internal Server Error", "message": "Chanakya is currently unavailable. Please try again later."},
    )

sessions: Dict[str, Any] = {}

print("🚀 Building Co-Pilot Graph...")
bot = build_copilot_graph()
print("✅ Graph built successfully.")

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    response: str
    current_stage: str
    applicant_data: Optional[Dict[str, Any]] = None
    final_decision: Optional[str] = None


@app.get("/")
async def root():
    return {
        "status": "online", 
        "service": "Agent Chanakya",
        "version": "1.0.0"
    }

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    
    crud.create_message(
        db=db, 
        session_id=request.session_id, 
        role="user", 
        content=request.message
    )
    print(f"📩 Received message for session {request.session_id}: {request.message}")

    if request.session_id not in sessions:
        print(f"   🔍 Session {request.session_id} not in RAM. Checking DB...")
        history = crud.get_chat_history(db, request.session_id)
        
        if history:
            print(f"   ♻️  Found {len(history)} past messages in DB. Restoring...")
            
            restored_messages = []
            found_applicant_id = "UNKNOWN"
            found_applicant_data = {}
            for msg in history:
                content = msg.content
                if msg.role == "user" and "Start interview for" in content:
                    match = re.search(r"Start interview for (\w+)", content)
                    if match:
                        found_applicant_id = match.group(1)
                        print(f"   🕵️‍♂️ Detected Applicant ID from history: {found_applicant_id}")
                        found_applicant_data = load_applicant(found_applicant_id)

                if msg.role == "user":
                    restored_messages.append(HumanMessage(content=content))
                elif msg.role == "ai":
                    restored_messages.append(AIMessage(content=content))
            
            sessions[request.session_id] = {
                "messages": restored_messages,
                "current_stage": "IDLE", 
                "applicant_id": found_applicant_id,
                "applicant_data": found_applicant_data
            }
        else:
            print(f"   ✨ New Session Created: {request.session_id}")
            sessions[request.session_id] = {
                "messages": [],
                "current_stage": "IDLE",
                "applicant_id": "",
                "applicant_data": {}
            }
    
    current_state = sessions[request.session_id]
    
    last_msg_content = current_state["messages"][-1].content if current_state["messages"] else ""
    if last_msg_content != request.message:
        current_state["messages"].append(HumanMessage(content=request.message))
    
    try:
        new_state = bot.invoke(current_state)
        sessions[request.session_id].update(new_state)
        
        last_message = new_state["messages"][-1]
        
        crud.create_message(
            db=db, 
            session_id=request.session_id, 
            role="ai", 
            content=last_message.content
        )
        
        final_decision = new_state.get("final_decision")

        return ChatResponse(
            response=last_message.content,
            current_stage=new_state.get("current_stage", "UNKNOWN"),
            applicant_data=sessions[request.session_id].get("applicant_data"),
            final_decision=final_decision
        )
        
    except Exception as e:
        print(f"❌ Error processing graph: {e}")
        raise e
    
if __name__ == "__main__":
    uvicorn.run("chanakya.main:app", host="0.0.0.0", port=8000, reload=True)