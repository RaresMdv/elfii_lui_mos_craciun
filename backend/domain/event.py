from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class EventStatus(str, Enum):
    """Calculat în baza de date față de NOW(), ca să nu depindem de ceasul clientului."""
    UPCOMING = "upcoming"  # încă nu a început
    ONGOING = "ongoing"    # a început și nu s-a terminat
    PAST = "past"          # s-a terminat


class EventPeriod(str, Enum):
    """Filtrul folosit de GET /events."""
    PRESENT = "present"  # în desfășurare + viitoare (ordonate crescător după dată)
    PAST = "past"        # trecute (cele mai recente primele)
    ALL = "all"


class Event(BaseModel):
    id: int
    title: str
    descriere: str
    locatie: str
    data: datetime
    data_sfarsit: Optional[datetime] = None
    image_url: Optional[str] = None
    created_at: Optional[datetime] = None
    status: EventStatus


class EventList(BaseModel):
    items: list[Event]
    total: int


def _check_interval(data: Optional[datetime], data_sfarsit: Optional[datetime]) -> None:
    if data is not None and data_sfarsit is not None and data_sfarsit < data:
        raise ValueError("Data de sfârșit nu poate fi înaintea datei de început")


class EventCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=150)
    descriere: str = Field(min_length=1, max_length=5000)
    locatie: str = Field(min_length=1, max_length=200)
    data: datetime
    data_sfarsit: Optional[datetime] = None
    image_url: Optional[str] = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def validate_interval(self):
        if self.image_url == "":
            self.image_url = None
        _check_interval(self.data, self.data_sfarsit)
        return self


class EventUpdate(BaseModel):
    """Actualizare parțială: se modifică doar câmpurile trimise.
    `data_sfarsit` și `image_url` pot fi trimise ca null pentru a fi șterse."""
    model_config = ConfigDict(str_strip_whitespace=True)

    title: Optional[str] = Field(default=None, min_length=1, max_length=150)
    descriere: Optional[str] = Field(default=None, min_length=1, max_length=5000)
    locatie: Optional[str] = Field(default=None, min_length=1, max_length=200)
    data: Optional[datetime] = None
    data_sfarsit: Optional[datetime] = None
    image_url: Optional[str] = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def validate_fields(self):
        for required in ("title", "descriere", "locatie", "data"):
            if required in self.model_fields_set and getattr(self, required) is None:
                raise ValueError(f"Câmpul '{required}' nu poate fi gol")
        if self.image_url == "":
            self.image_url = None
        _check_interval(self.data, self.data_sfarsit)
        return self

    def changes(self) -> dict:
        return self.model_dump(exclude_unset=True)
