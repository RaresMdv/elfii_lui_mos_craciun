from pydantic import BaseModel, EmailStr
from domain.enums import UserRole

class User(BaseModel):
    id: int
    username: str
    mail: str
    parola: str
    role: UserRole

class UserCreate(BaseModel):
    username: str
    mail: EmailStr
    parola: str

class UserLogin(BaseModel):
    username: str
    parola: str

class PasswordChange(BaseModel):
    old_password: str
    new_password: str

class RoleUpdate(BaseModel):
    role: UserRole

class UserOut(BaseModel):
    id: int
    username: str
    mail: str
    role: UserRole

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut