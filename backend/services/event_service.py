import io
from typing import Optional
import qrcode
from fastapi import HTTPException, status
from domain.event import EventCreate, EventOut, EventUpdate, OrganizerEventOut, RegistrationOut
from domain.user import User
from repositories.event_repository import EventRepository

ADMIN_ROLES = {"admin", "superadmin"}


class EventService:
    def __init__(self, repo: EventRepository):
        self.repo = repo

    def list_events(self, upcoming_only: bool = False, limit: Optional[int] = None) -> list[EventOut]:
        rows = self.repo.list_events(upcoming_only, limit)
        return [EventOut(**row) for row in rows]

    def get_event(self, event_id: int) -> EventOut:
        event = self.repo.get_event_by_id(event_id)
        if not event or event["status"] != "approved":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Evenimentul nu a fost găsit",
            )
        return EventOut(**event)

    def create_event(self, organizer_id: int, data: EventCreate) -> OrganizerEventOut:
        created = self.repo.create_event(data, organizer_id=organizer_id, event_status="approved")
        return OrganizerEventOut(**created)

    def update_event(self, event_id: int, data: EventUpdate) -> OrganizerEventOut:
        updated = self.repo.update_event(event_id, data)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Evenimentul nu a fost găsit",
            )
        return OrganizerEventOut(**updated)

    def propose_event(self, user_id: int, data: EventCreate) -> EventOut:
        created = self.repo.create_event(data, organizer_id=user_id, event_status="pending")
        created.pop("qr_token", None)
        created.pop("participants_count", None)
        return EventOut(**created)

    def get_my_proposals(self, user_id: int) -> list[EventOut]:
        rows = self.repo.get_user_proposals(user_id)
        return [EventOut(**row) for row in rows]

    def get_pending_events(self) -> list[OrganizerEventOut]:
        rows = self.repo.get_pending_events()
        return [OrganizerEventOut(**row) for row in rows]

    def review_event(self, event_id: int, new_status: str) -> OrganizerEventOut:
        event = self.repo.get_event_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Evenimentul nu există",
            )
        updated = self.repo.update_event_status(event_id, new_status)
        return OrganizerEventOut(**updated)

    def get_my_organized_events(self, organizer_id: int) -> list[OrganizerEventOut]:
        rows = self.repo.get_events_by_organizer(organizer_id)
        return [OrganizerEventOut(**row) for row in rows]

    def generate_event_qr_png(self, event_id: int, current_user: User) -> io.BytesIO:
        event = self.repo.get_event_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Evenimentul nu există",
            )

        user_role = str(getattr(current_user.role, "value", current_user.role)).lower()
        if user_role not in ADMIN_ROLES:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Doar administratorii pot accesa codul QR",
            )

        qr_img = qrcode.make(event["qr_token"])
        buffer = io.BytesIO()
        qr_img.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer

    def register_to_event(self, event_id: int, user_id: int) -> RegistrationOut:
        event = self.repo.get_event_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Evenimentul nu există",
            )

        if event["status"] != "approved":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Acest eveniment nu a fost încă aprobat",
            )

        existing = self.repo.get_registration(event_id, user_id)
        if existing:
            if existing["status"] == "registered":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Ești deja înscris la acest eveniment",
                )
            if existing["status"] == "attended":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Ai participat deja la acest eveniment",
                )

        if event["max_participants"] is not None:
            current_count = self.repo.count_active_registrations(event_id)
            if current_count >= event["max_participants"]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Nu mai sunt locuri disponibile la acest eveniment",
                )

        reg = self.repo.upsert_registration(event_id, user_id)
        return RegistrationOut(**reg)

    def cancel_registration(self, event_id: int, user_id: int) -> dict:
        ok = self.repo.cancel_registration(event_id, user_id)
        if not ok:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Nu ai o înscriere activă la acest eveniment",
            )
        return {"message": "Înscrierea a fost anulată cu succes"}

    def get_my_registrations(self, user_id: int) -> list[RegistrationOut]:
        rows = self.repo.get_user_registrations(user_id)
        return [RegistrationOut(**row) for row in rows]

    def delete_event(self, event_id: int, current_user: User) -> dict:
        event = self.repo.get_event_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Evenimentul nu a fost găsit",
            )

        user_role = str(getattr(current_user.role, "value", current_user.role)).lower()
        if user_role not in ADMIN_ROLES:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Doar administratorii pot șterge acest eveniment",
            )

        self.repo.delete_event(event_id)
        return {"message": "Evenimentul a fost șters"}