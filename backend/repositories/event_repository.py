from typing import Optional
from core.database import get_db_cursor
from domain.event import Event, EventCreate, EventUpdate

COLUMNS = "id, title, descriere, locatie, data"


class EventRepository:
    def list(self, upcoming_only: bool = False, limit: Optional[int] = None) -> list[Event]:
        query = f"SELECT {COLUMNS} FROM events"
        params: list = []
        if upcoming_only:
            query += " WHERE data >= NOW()"
        query += " ORDER BY data ASC, id ASC"
        if limit is not None:
            query += " LIMIT %s"
            params.append(limit)
        with get_db_cursor() as cur:
            cur.execute(query, params)
            return [Event(**row) for row in cur.fetchall()]

    def get_by_id(self, event_id: int) -> Optional[Event]:
        with get_db_cursor() as cur:
            cur.execute(f"SELECT {COLUMNS} FROM events WHERE id = %s", (event_id,))
            row = cur.fetchone()
            return Event(**row) if row else None

    def create(self, data: EventCreate) -> Event:
        with get_db_cursor() as cur:
            cur.execute(
                f"""
                INSERT INTO events (title, descriere, locatie, data)
                VALUES (%s, %s, %s, %s)
                RETURNING {COLUMNS}
                """,
                (data.title, data.descriere, data.locatie, data.data),
            )
            return Event(**cur.fetchone())

    def update(self, event_id: int, data: EventUpdate) -> Optional[Event]:
        fields = {k: v for k, v in data.model_dump().items() if v is not None}
        if not fields:
            return self.get_by_id(event_id)
        # cheile vin din modelul Pydantic (nu din input-ul utilizatorului), deci f-string e sigur aici
        set_clause = ", ".join(f"{k} = %s" for k in fields)
        with get_db_cursor() as cur:
            cur.execute(
                f"UPDATE events SET {set_clause} WHERE id = %s RETURNING {COLUMNS}",
                list(fields.values()) + [event_id],
            )
            row = cur.fetchone()
            return Event(**row) if row else None

    def delete(self, event_id: int) -> bool:
        with get_db_cursor() as cur:
            cur.execute("DELETE FROM events WHERE id = %s", (event_id,))
            return cur.rowcount > 0
