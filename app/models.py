from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime


class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    temperature: Optional[float] = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=500, ge=1, le=4096)


class ChatResponse(BaseModel):
    message: str
    model: str
    tokens_used: Optional[int] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + 'Z')


class HealthResponse(BaseModel):
    status: str
    ollama_status: str
    model: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + 'Z')
