from sqlalchemy.orm import Session
from src.chanakya.models.chat import ChatMessage
from typing import List

def create_message(db: Session, session_id: str, role: str, content: str):
    message = ChatMessage(session_id=session_id, role=role, content=content)
    db.add(message)
    db.commit()
    db.refresh(message)
    return message

def get_chat_history(db: Session, session_id: str) -> List[ChatMessage]:
    return db.query(ChatMessage)\
             .filter(ChatMessage.session_id == session_id)\
             .order_by(ChatMessage.created_at.asc())\
             .all()
             