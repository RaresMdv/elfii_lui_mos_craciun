from typing import Optional

from core.database import get_db_cursor
from domain.event import Event, EventCreate, EventPeriod

# Un eveniment fără dată de sfârșit se consideră încheiat imediat după ora de început.
END_EXPR = "COALESCE(data_sfarsit, data)"
STATUS_EXPR = f"""
    CASE
        WHEN data > NOW() THEN 'upcoming'
        WHEN {END_EXPR} >= NOW() THEN 'ongoing'
        ELSE 'past'
    END AS status
"""
COLUMNS = f"""
    id, title, COALESCE(descriere, '') AS descriere, COALESCE(locatie, '') AS locatie,
    data, data_sfarsit, image_url, created_at, {STATUS_EXPR}
"""

PERIOD_FILTERS = {
    EventPeriod.PRESENT: (f"data IS NOT NULL AND {END_EXPR} >= NOW()", "data ASC, id ASC"),
    EventPeriod.PAST: (f"data IS NOT NULL AND {END_EXPR} < NOW()", "data DESC, id DESC"),
    EventPeriod.ALL: ("data IS NOT NULL", "data DESC, id DESC"),
}

# Coloanele care pot fi modificate prin update (whitelist explicit pentru SQL dinamic)
UPDATABLE = ("title", "descriere", "locatie", "data", "data_sfarsit", "image_url")


class EventRepository:
    def list(self, period: EventPeriod, limit: Optional[int] = None, offset: int = 0) -> tuple[list[Event], int]:
        where, order = PERIOD_FILTERS[period]
        query = f"SELECT {COLUMNS} FROM events WHERE {where} ORDER BY {order}"
        params: list = []
        if limit is not None:
            query += " LIMIT %s"
            params.append(limit)
        if offset:
            query += " OFFSET %s"
            params.append(offset)
        with get_db_cursor() as cur:
            cur.execute(query, params)
            items = [Event(**row) for row in cur.fetchall()]
            cur.execute(f"SELECT COUNT(*) AS total FROM events WHERE {where}")
            total = cur.fetchone()["total"]
        return items, total

    def get_by_id(self, event_id: int) -> Optional[Event]:
        with get_db_cursor() as cur:
            cur.execute(f"SELECT {COLUMNS} FROM events WHERE id = %s AND data IS NOT NULL", (event_id,))
            row = cur.fetchone()
            return Event(**row) if row else None

    def create(self, data: EventCreate) -> Event:
        with get_db_cursor() as cur:
            cur.execute(
                f"""
                INSERT INTO events (title, descriere, locatie, data, data_sfarsit, image_url)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING {COLUMNS}
                """,
                (data.title, data.descriere, data.locatie, data.data, data.data_sfarsit, data.image_url),
            )
            return Event(**cur.fetchone())

    def update(self, event_id: int, fields: dict) -> Optional[Event]:
        fields = {k: v for k, v in fields.items() if k in UPDATABLE}
        if not fields:
            return self.get_by_id(event_id)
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
