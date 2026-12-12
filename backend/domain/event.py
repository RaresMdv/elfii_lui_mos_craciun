from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field

EnergyLevel = Literal["low", "medium", "high"]
SocialType = Literal["solo", "small_group", "community"]
EventCategory = Literal["miscare", "voluntariat", "comunitate", "sport_natura", "creare", "mental"]
StressTrigger = Literal["screens", "burnout", "loneliness", "boredom", "anxiety"]
EventStatus = Literal["pending", "approved", "rejected"]

class UserProfileIn(BaseModel):
    energy_level: EnergyLevel
    social_preference: SocialType
    preferred_categories: list[EventCategory] = Field(..., min_length=1, max_length=6)
    stress_trigger: StressTrigger


class UserProfileOut(UserProfileIn):
    user_id: int
    dopamine_archetype: str
    archetype_description: str
    daily_reset_tip: str
    updated_at: datetime


class EventOut(BaseModel):
    id: int
    organizer_id: Optional[int] = None
    title: str
    category: EventCategory
    description: str
    location_name: str
    latitude: float
    longitude: float
    event_date: Optional[datetime] = None
    schedule_text: str
    social_type: SocialType
    energy_level: EnergyLevel
    dopamine_tip: Optional[str] = None
    external_url: Optional[str] = None
    max_participants: Optional[int] = None
    distance_km: Optional[float] = None
    match_score: Optional[int] = None
    match_reasons: list[str] = Field(default_factory=list)

class EventCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=150)
    category: EventCategory
    description: str = Field(..., min_length=5)
    location_name: str = Field(..., min_length=2, max_length=150)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    event_date: Optional[datetime] = None
    schedule_text: str = Field(..., min_length=2, max_length=120)
    social_type: SocialType
    energy_level: EnergyLevel
    dopamine_tip: Optional[str] = Field(None, max_length=220)
    external_url: Optional[str] = None
    max_participants: Optional[int] = Field(None, gt=0)


class OrganizerEventOut(EventOut):
    qr_token: str
    participants_count: int = 0
    status: EventStatus = "approved"


class RegistrationOut(BaseModel):
    id: int
    event_id: int
    event_title: str
    location_name: str
    schedule_text: str
    event_date: Optional[datetime] = None
    status: str
    registered_at: datetime