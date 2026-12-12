from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class QRScanRequest(BaseModel):
    qr_token: str = Field(..., min_length=10, description="Token-ul extras din codul QR scanat")
    personal_note: Optional[str] = Field(None, max_length=500, description="Notiță opțională de la eveniment")


class MemoryNoteUpdate(BaseModel):
    personal_note: str = Field(..., min_length=1, max_length=500)


class MemoryOut(BaseModel):
    id: int
    user_id: int
    event_id: Optional[int] = None
    event_title: str
    event_category: str
    location_name: str
    latitude: float
    longitude: float
    personal_note: Optional[str] = None
    visited_at: datetime


class MemoryStatsOut(BaseModel):
    total_memories: int
    by_category: dict[str, int]

class MemoryStatsOut(BaseModel):
    total_memories: int
    dopamine_points: int
    current_streak_days: int
    level_title: str
    by_category: dict[str, int]

