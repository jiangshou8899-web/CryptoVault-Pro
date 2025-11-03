from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from .user import UserProfile

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[int] = None
    token_type: Optional[str] = None

class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    user: UserProfile

class TwoFAResponse(BaseModel):
    message: str
    requires_2fa: bool

class TwoFARequest(BaseModel):
    user_id: int
    code: str