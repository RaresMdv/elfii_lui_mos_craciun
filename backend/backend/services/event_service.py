from typing import Optional
from fastapi import HTTPException, status
from domain.event import Event, EventCreate, EventUpdate
from repositories.event_repository import EventRepository


class EventService:
    def __init__(self, repo: EventRepository):
        self.repo = repo

    def list_events(self, upcoming_only: bool = False, limit: Optional[int] = None) -> list[Event]:
        return self.repo.list(upcoming_only, limit)

    def get_event(self, event_id: int) -> Event:
        event = self.repo.get_by_id(event_id)
        if not event:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evenimentul nu a fost găsit")
        return event

    def create_event(self, data: EventCreate) -> Event:
        return self.repo.create(data)

    def update_event(self, event_id: int, data: EventUpdate) -> Event:
        event = self.repo.update(event_id, data)
        if not event:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evenimentul nu a fost găsit")
        return event

    def delete_event(self, event_id: int) -> dict:
        if not self.repo.delete(event_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evenimentul nu a fost găsit")
        return {"message": "Evenimentul a fost șters"}
