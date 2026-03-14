from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional

class RegisterRequest(BaseModel):
    mobile: str
    name: str
    password: str

class LoginRequest(BaseModel):
    mobile: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: UUID
    mobile: str
    name: Optional[str]
    last_seen: datetime

    model_config = {"from_attributes": True}

class MessageIn(BaseModel):
    receiver_id: str
    content: str

class MessageOut(BaseModel):
    id: str
    sender_id: str
    receiver_id: str
    content: str
    timestamp: datetime
    is_read: bool