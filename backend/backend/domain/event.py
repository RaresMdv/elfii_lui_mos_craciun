from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class Event(BaseModel):
    id: int
    title: str
    descriere: str
    locatie: str
    data: datetime


class EventCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=150)
    descriere: str = Field(min_length=1, max_length=5000)
    locatie: str = Field(min_length=1, max_length=200)
    data: datetime


class EventUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: Optional[str] = Field(default=None, min_length=1, max_length=150)
    descriere: Optional[str] = Field(default=None, min_length=1, max_length=5000)
    locatie: Optional[str] = Field(default=None, min_length=1, max_length=200)
    data: Optional[datetime] = None
