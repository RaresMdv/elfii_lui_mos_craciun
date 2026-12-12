from datetime import datetime
from pydantic import BaseModel, Field


class NeedCreate(BaseModel):
    titlu: str = Field(..., min_length=2, max_length=150)
    categorie: str = Field(default="Altele", max_length=80)
    descriere: str = Field(default="")
    cantitate_necesara: int = Field(default=1, ge=1)
    letter_id: int | None = None


class NeedUpdate(BaseModel):
    titlu: str | None = Field(default=None, min_length=2, max_length=150)
    categorie: str | None = Field(default=None, max_length=80)
    descriere: str | None = None
    cantitate_necesara: int | None = Field(default=None, ge=1)
    cantitate_donata: int | None = Field(default=None, ge=0)
    letter_id: int | None = None


class NeedDonate(BaseModel):
    cantitate: int = Field(default=1, ge=1, le=50)


class NeedOut(BaseModel):
    id: int
    titlu: str
    categorie: str
    descriere: str
    cantitate_necesara: int
    cantitate_donata: int
    letter_id: int | None = None
    letter_nume: str | None = None
    created_at: datetime