from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class UserInfo(BaseModel):
    id: int
    full_name: str
    role: str

class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    user: UserInfo

class LoginRequest(BaseModel):
    email: str
    password: str


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    
class UserChange(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str] = None
    is_active: bool

    class Config:
        from_attributes = True



class EmailVerification(BaseModel):
    email: EmailStr
    code: str


class TokenRefreshResponse(BaseModel):
    access_token: str


class TokenRefreshRequest(BaseModel):
    refresh_token: str