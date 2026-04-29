from pydantic import BaseModel, EmailStr
from typing import Optional

class UserBase(BaseModel):
    name: str
    email: EmailStr


class UserCreate(UserBase):
    password: str
    role: str = "user"

class UserUpdate(UserBase):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    role: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


# 👤 Normal response (NO password)
class UserResponse(UserBase):
    id: int
    role: str

    class Config:
        from_attributes = True


# 🔐 Admin response (includes hashed password)
class UserAdminResponse(UserResponse):
    hashed_password: str


class Token(BaseModel):
    access_token: str
    token_type: str