from typing import Optional

from fastapi import HTTPException, status

from domain.event import Event, EventCreate, EventList, EventPeriod, EventUpdate
from repositories.event_repository import EventRepository

NOT_FOUND = "Evenimentul nu a fost găsit"


class EventService:
    def __init__(self, repo: EventRepository):
        self.repo = repo

    def list_events(self, period: EventPeriod, limit: Optional[int] = None, offset: int = 0) -> EventList:
        items, total = self.repo.list(period, limit, offset)
        return EventList(items=items, total=total)

    def get_event(self, event_id: int) -> Event:
        event = self.repo.get_by_id(event_id)
        if not event:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND)
        return event

    def create_event(self, data: EventCreate) -> Event:
        return self.repo.create(data)

    def update_event(self, event_id: int, data: EventUpdate) -> Event:
        current = self.get_event(event_id)
        changes = data.changes()

        # Validăm intervalul pe valorile finale (unele pot rămâne cele vechi)
        start = changes.get("data", current.data)
        end = changes["data_sfarsit"] if "data_sfarsit" in changes else current.data_sfarsit
        if end is not None and end < start:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Data de sfârșit nu poate fi înaintea datei de început",
            )

        event = self.repo.update(event_id, changes)
        if not event:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND)
        return event

    def delete_event(self, event_id: int) -> dict:
        if not self.repo.delete(event_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND)
        return {"message": "Evenimentul a fost șters"}
