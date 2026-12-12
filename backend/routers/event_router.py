from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from core.security import get_current_user
from domain.event import EventCreate, EventOut, EventUpdate, OrganizerEventOut, RegistrationOut
from domain.user import User
from repositories.event_repository import EventRepository
from services.event_service import EventService

router = APIRouter(prefix="/events", tags=["Evenimente, Înscrieri & QR"])

ADMIN_ROLES = {"admin", "superadmin"}


def get_event_service() -> EventService:
    return EventService(EventRepository())


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    user_role = str(getattr(current_user.role, "value", current_user.role)).lower()
    if user_role not in ADMIN_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acces permis doar administratorilor",
        )
    return current_user


# --- Rute statice (înaintea celor cu /{event_id}) ---

@router.post("/propose", response_model=EventOut)
def propose_event(
    data: EventCreate,
    current_user: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
):
    return service.propose_event(current_user.id, data)


@router.get("/my-proposals", response_model=list[EventOut])
def get_my_proposals(
    current_user: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
):
    return service.get_my_proposals(current_user.id)


@router.get("/pending", response_model=list[OrganizerEventOut])
def get_pending_events(
    current_admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    return service.get_pending_events()


@router.get("/organized", response_model=list[OrganizerEventOut])
def get_my_organized_events(
    current_admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    return service.get_my_organized_events(current_admin.id)


@router.get("/my-registrations", response_model=list[RegistrationOut])
def get_my_registrations(
    current_user: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
):
    return service.get_my_registrations(current_user.id)


# --- Public (fără autentificare — compatibil cu frontend-ul existent) ---

@router.get("", response_model=list[EventOut])
def list_events(
    upcoming_only: bool = False,
    limit: Optional[int] = Query(None, ge=1, le=100),
    service: EventService = Depends(get_event_service),
):
    return service.list_events(upcoming_only, limit)


@router.get("/{event_id}", response_model=EventOut)
def get_event(event_id: int, service: EventService = Depends(get_event_service)):
    return service.get_event(event_id)


# --- Administrare & Moderare (admin / superadmin) ---

@router.post("", response_model=OrganizerEventOut, status_code=201)
def create_event(
    data: EventCreate,
    current_admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    return service.create_event(current_admin.id, data)


@router.put("/{event_id}", response_model=OrganizerEventOut)
def update_event(
    event_id: int,
    data: EventUpdate,
    current_admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    return service.update_event(event_id, data)


@router.patch("/{event_id}/approve", response_model=OrganizerEventOut)
def approve_event(
    event_id: int,
    current_admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    return service.review_event(event_id, "approved")


@router.patch("/{event_id}/reject", response_model=OrganizerEventOut)
def reject_event(
    event_id: int,
    current_admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    return service.review_event(event_id, "rejected")


@router.get("/{event_id}/qr", responses={200: {"content": {"image/png": {}}}})
def get_event_qr_code(
    event_id: int,
    current_admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    qr_buffer = service.generate_event_qr_png(event_id, current_admin)
    return StreamingResponse(qr_buffer, media_type="image/png")


@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    current_admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
):
    return service.delete_event(event_id, current_admin)


# --- Înscrieri utilizatori ---

@router.post("/{event_id}/register", response_model=RegistrationOut)
def register_to_event(
    event_id: int,
    current_user: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
):
    return service.register_to_event(event_id, current_user.id)


@router.delete("/{event_id}/register")
def cancel_registration(
    event_id: int,
    current_user: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
):
    return service.cancel_registration(event_id, current_user.id)