from typing import Optional
from fastapi import APIRouter, Depends, Query
from core.security import require_superadmin
from domain.event import Event, EventCreate, EventUpdate
from domain.user import User
from repositories.event_repository import EventRepository
from services.event_service import EventService

router = APIRouter(prefix="/events", tags=["Evenimente"])


def get_event_service() -> EventService:
    return EventService(EventRepository())


# --- Public (fără autentificare) ---

@router.get("", response_model=list[Event])
def list_events(
    upcoming_only: bool = False,
    limit: Optional[int] = Query(None, ge=1, le=100),
    service: EventService = Depends(get_event_service),
):
    return service.list_events(upcoming_only, limit)


@router.get("/{event_id}", response_model=Event)
def get_event(event_id: int, service: EventService = Depends(get_event_service)):
    return service.get_event(event_id)


# --- Doar Moș Crăciun (superadmin) ---

@router.post("", response_model=Event, status_code=201)
def create_event(
    data: EventCreate,
    _: User = Depends(require_superadmin),
    service: EventService = Depends(get_event_service),
):
    return service.create_event(data)


@router.put("/{event_id}", response_model=Event)
def update_event(
    event_id: int,
    data: EventUpdate,
    _: User = Depends(require_superadmin),
    service: EventService = Depends(get_event_service),
):
    return service.update_event(event_id, data)


@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    _: User = Depends(require_superadmin),
    service: EventService = Depends(get_event_service),
):
    return service.delete_event(event_id)
