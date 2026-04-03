from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class UserCreate(BaseModel):
    user_id: str


class UserOut(BaseModel):
    user_id: str
    created_at: datetime


class SessionCreate(BaseModel):
    user_id: str
    title: str = "New Chat"


class SessionOut(BaseModel):
    session_id: str
    user_id: str
    title: str
    created_at: datetime


class MessageOut(BaseModel):
    role: str
    content: str
    model: Optional[str]
    timestamp: datetime


class ChatRequest(BaseModel):
    user_id: str
    session_id: str
    message: str
    model: str = "qwen2.5:3b"
    temperature: float = 0.7


class ChatResponse(BaseModel):
    user_id: str
    session_id: str
    response: str
    model: str


class HistoryOut(BaseModel):
    user_id: str
    session_id: str
    title: str
    messages: List[MessageOut]
