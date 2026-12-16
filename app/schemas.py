from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=30)
    password: str = Field(..., min_length=4, max_length=50)

class Token(BaseModel):
    access_token: str
    token_type: str

class SessionResponse(BaseModel):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    session_id: int
    text: str = Field(..., min_length=1, max_length=1000)

    @field_validator("text")
    @classmethod
    def text_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Сообщение не может состоять только из пробелов")
        return v.strip()

class MessageResponse(BaseModel):
    id: int
    sender: str
    text: str
    created_at: datetime

    class Config:
        from_attributes = True

class ChatReplyResponse(BaseModel):
    user_message: MessageResponse
    bot_message: MessageResponse
