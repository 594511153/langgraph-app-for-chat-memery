from pydantic import BaseModel, Field
from typing import Literal, List, Optional
from datetime import datetime


Role = Literal["system", "user", "assistant"]


class Message(BaseModel):
    role: Role
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Conversation(BaseModel):
    id: str
    title: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    messages: List[Message] = Field(default_factory=list)


class CreateConversationResponse(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime


class RenameConversationRequest(BaseModel):
    title: str


class ChatRequest(BaseModel):
    conversation_id: str
    message: str


class ChatResponse(BaseModel):
    conversation_id: str
    assistant_message: Message
    title: Optional[str] = None
