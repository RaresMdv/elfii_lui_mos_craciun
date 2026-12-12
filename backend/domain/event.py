from datetime import datetime
from typing import Any, Literal, Optional
from pydantic import BaseModel, Field, model_validator

EventCategory = Literal[
    "miscare",
    "natura",
    "creativitate",
    "socializare",
    "mindfulness",
    "voluntariat",
    "cultura",
    "relaxare",
]
SocialType = Literal["solo", "small_group", "community"]
EnergyLevel = Literal["low", "medium", "high"]
EventStatus = Literal["pending", "approved", "rejected"]


class UserProfileIn(BaseModel):
    energy_level: EnergyLevel
    social_preference: SocialType
    preferred_categories: list[EventCategory] = Field(default_factory=list)
    stress_trigger: Optional[str] = Field(None, max_length=300)


class UserProfileOut(UserProfileIn):
    user_id: int
    dopamine_archetype: str
    updated_at: datetime
    daily_reset_tip: Optional[str] = None


class EventCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=150)
    # Câmpuri din formularul colegului (RO)
    descriere: Optional[str] = None
    locatie: Optional[str] = None
    data: Optional[datetime] = None
    # Câmpuri extinse pentru recomandări / propuneri (EN)
    category: EventCategory = "miscare"
    description: Optional[str] = None
    location_name: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    event_date: Optional[datetime] = None
    schedule_text: Optional[str] = Field(None, max_length=120)
    social_type: SocialType = "solo"
    energy_level: EnergyLevel = "medium"
    dopamine_tip: Optional[str] = None
    external_url: Optional[str] = None
    max_participants: Optional[int] = Field(None, ge=1)

    @model_validator(mode="before")
    @classmethod
    def sync_ro_en_fields(cls, values: Any) -> Any:
        if isinstance(values, dict):
            desc = values.get("description") or values.get("descriere") or ""
            loc = values.get("location_name") or values.get("locatie") or ""
            dt = values.get("event_date") or values.get("data")
            values["description"] = desc
            values["descriere"] = desc
            values["location_name"] = loc
            values["locatie"] = loc
            values["event_date"] = dt
            values["data"] = dt
        return values


class EventUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=150)
    descriere: Optional[str] = None
    locatie: Optional[str] = None
    data: Optional[datetime] = None
    category: Optional[EventCategory] = None
    description: Optional[str] = None
    location_name: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    event_date: Optional[datetime] = None
    schedule_text: Optional[str] = Field(None, max_length=120)
    social_type: Optional[SocialType] = None
    energy_level: Optional[EnergyLevel] = None
    dopamine_tip: Optional[str] = None
    external_url: Optional[str] = None
    max_participants: Optional[int] = Field(None, ge=1)

    @model_validator(mode="before")
    @classmethod
    def sync_ro_en_fields(cls, values: Any) -> Any:
        if isinstance(values, dict):
            if "descriere" in values and "description" not in values:
                values["description"] = values["descriere"]
            elif "description" in values and "descriere" not in values:
                values["descriere"] = values["description"]

            if "locatie" in values and "location_name" not in values:
                values["location_name"] = values["locatie"]
            elif "location_name" in values and "locatie" not in values:
                values["locatie"] = values["location_name"]

            if "data" in values and "event_date" not in values:
                values["event_date"] = values["data"]
            elif "event_date" in values and "data" not in values:
                values["data"] = values["event_date"]
        return values


class EventOut(BaseModel):
    id: int
    organizer_id: Optional[int] = None
    title: str
    # Câmpuri așteptate de frontend-ul colegului (Events.jsx / Home.jsx)
    descriere: str = ""
    locatie: str = ""
    data: Optional[datetime] = None
    # Câmpuri extinse pentru recomandări / propuneri
    category: str = "miscare"
    description: str = ""
    location_name: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    event_date: Optional[datetime] = None
    schedule_text: Optional[str] = None
    social_type: SocialType = "solo"
    energy_level: EnergyLevel = "medium"
    dopamine_tip: Optional[str] = None
    external_url: Optional[str] = None
    max_participants: Optional[int] = None
    distance_km: Optional[float] = None
    match_score: Optional[int] = None
    match_reasons: list[str] = Field(default_factory=list)
    status: EventStatus = "approved"


Event = EventOut


class OrganizerEventOut(EventOut):
    qr_token: str
    participants_count: int = 0


class RegistrationOut(BaseModel):
    id: int
    event_id: int
    event_title: str
    location_name: Optional[str] = None
    schedule_text: Optional[str] = None
    event_date: Optional[datetime] = None
    status: str
    registered_at: datetime