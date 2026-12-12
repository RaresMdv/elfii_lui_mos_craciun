from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from domain.enums import LetterStatus

class Letter(BaseModel):
    id: int
    nume: str
    varsta: int
    gen: str
    descriere: str
    status: LetterStatus
    user_id: Optional[int] = None
    claimed_at: Optional[datetime] = None
    image_url: str | None = None

class LetterCreate(BaseModel):
    nume: str
    varsta: int = Field(gt=0, lt=18)
    gen: str
    descriere: str
    image_url: str | None = None

class LetterUpdate(BaseModel):
    nume: Optional[str] = None
    varsta: Optional[int] = Field(default=None, gt=0, lt=18)
    gen: Optional[str] = None
    descriere: Optional[str] = None
    image_url: str | None = None

class LetterOut(BaseModel):
    id: int
    nume: str
    varsta: int
    gen: str
    descriere: str
    status: LetterStatus
    user_id: Optional[int] = None
    claimed_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    image_url: str | None = None

class PaginatedLetters(BaseModel):
    items: list[LetterOut]
    total: int
    page: int
    limit: int
    total_pages: int

class ReceptionOrderOut(BaseModel):
    id: int
    nume: str
    varsta: int
    status: LetterStatus
    user_id: Optional[int] = None
    username: Optional[str] = None
    claimed_at: Optional[datetime] = None

class ReceptionAction(BaseModel):
    action: str