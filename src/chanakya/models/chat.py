from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from src.chanakya.database import Base 

class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True) 
    role = Column(String) 
    content = Column(Text) 
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<ChatMessage(role={self.role}, session_id={self.session_id})>"