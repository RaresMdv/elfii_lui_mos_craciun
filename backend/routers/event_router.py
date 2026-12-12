from typing import Optional

from fastapi import APIRouter, Depends, Query

from core.security import require_staff
from domain.event import Event, EventCreate, EventList, EventPeriod, EventUpdate
from domain.user import User
from repositories.event_repository import EventRepository
from services.event_service import EventService

router = APIRouter(prefix="/events", tags=["Evenimente"])


def get_event_service() -> EventService:
    return EventService(EventRepository())


# --- Public (fără autentificare) ---

@router.get("", response_model=EventList)
def list_events(
    period: EventPeriod = Query(EventPeriod.ALL, description="present = în desfășurare + viitoare, past = trecute"),
    limit: Optional[int] = Query(None, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: EventService = Depends(get_event_service),
):
    return service.list_events(period, limit, offset)


@router.get("/{event_id}", response_model=Event)
def get_event(event_id: int, service: EventService = Depends(get_event_service)):
    return service.get_event(event_id)


# --- Administrare: Moș Crăciun (superadmin) și moderatori ---

@router.post("", response_model=Event, status_code=201)
def create_event(
    data: EventCreate,
    _: User = Depends(require_staff),
    service: EventService = Depends(get_event_service),
):
    return service.create_event(data)


@router.put("/{event_id}", response_model=Event)
def update_event(
    event_id: int,
    data: EventUpdate,
    _: User = Depends(require_staff),
    service: EventService = Depends(get_event_service),
):
    return service.update_event(event_id, data)


@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    _: User = Depends(require_staff),
    service: EventService = Depends(get_event_service),
):
    return service.delete_event(event_id)
