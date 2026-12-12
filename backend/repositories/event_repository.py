from typing import Optional
from core.database import get_db_cursor
from domain.event import EventCreate, EventUpdate, UserProfileIn

PUBLIC_EVENT_COLUMNS = """
    id, organizer_id, title,
    COALESCE(descriere, description, '') AS descriere,
    COALESCE(locatie, location_name, '') AS locatie,
    COALESCE(data, event_date) AS data,
    category,
    COALESCE(description, descriere, '') AS description,
    COALESCE(location_name, locatie, '') AS location_name,
    latitude, longitude,
    COALESCE(event_date, data) AS event_date,
    schedule_text, social_type, energy_level,
    dopamine_tip, external_url, max_participants, status
"""

ADMIN_EVENT_COLUMNS = PUBLIC_EVENT_COLUMNS + ", qr_token::text AS qr_token"


class EventRepository:
    def upsert_profile(self, user_id: int, data: UserProfileIn, archetype: str) -> dict:
        with get_db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO user_profiles (
                    user_id, energy_level, social_preference,
                    preferred_categories, stress_trigger, dopamine_archetype, updated_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, NOW())
                ON CONFLICT (user_id) DO UPDATE SET
                    energy_level = EXCLUDED.energy_level,
                    social_preference = EXCLUDED.social_preference,
                    preferred_categories = EXCLUDED.preferred_categories,
                    stress_trigger = EXCLUDED.stress_trigger,
                    dopamine_archetype = EXCLUDED.dopamine_archetype,
                    updated_at = NOW()
                RETURNING user_id, energy_level, social_preference,
                          preferred_categories, stress_trigger, dopamine_archetype, updated_at
                """,
                (
                    user_id,
                    data.energy_level,
                    data.social_preference,
                    list(data.preferred_categories),
                    data.stress_trigger,
                    archetype,
                ),
            )
            return dict(cur.fetchone())

    def get_profile(self, user_id: int) -> Optional[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT user_id, energy_level, social_preference,
                       preferred_categories, stress_trigger, dopamine_archetype, updated_at
                FROM user_profiles
                WHERE user_id = %s
                """,
                (user_id,),
            )
            row = cur.fetchone()
            return dict(row) if row else None

    def list_events(self, upcoming_only: bool = False, limit: Optional[int] = None) -> list[dict]:
        query = f"SELECT {PUBLIC_EVENT_COLUMNS} FROM events WHERE status = 'approved'"
        params: list = []
        if upcoming_only:
            query += " AND COALESCE(data, event_date) >= NOW()"
        query += " ORDER BY COALESCE(data, event_date) ASC NULLS LAST, id ASC"
        if limit is not None:
            query += " LIMIT %s"
            params.append(limit)
        with get_db_cursor() as cur:
            cur.execute(query, params)
            return [dict(row) for row in cur.fetchall()]

    def get_active_events(self, category: Optional[str] = None) -> list[dict]:
        with get_db_cursor() as cur:
            if category:
                cur.execute(
                    f"""
                    SELECT {PUBLIC_EVENT_COLUMNS}
                    FROM events
                    WHERE category = %s
                      AND status = 'approved'
                      AND (COALESCE(event_date, data) IS NULL OR COALESCE(event_date, data) >= NOW())
                    ORDER BY COALESCE(event_date, data) ASC NULLS LAST, id ASC
                    """,
                    (category,),
                )
            else:
                cur.execute(
                    f"""
                    SELECT {PUBLIC_EVENT_COLUMNS}
                    FROM events
                    WHERE status = 'approved'
                      AND (COALESCE(event_date, data) IS NULL OR COALESCE(event_date, data) >= NOW())
                    ORDER BY COALESCE(event_date, data) ASC NULLS LAST, id ASC
                    """
                )
            return [dict(row) for row in cur.fetchall()]

    def create_event(
        self,
        data: EventCreate,
        organizer_id: Optional[int] = None,
        event_status: str = "approved",
    ) -> dict:
        desc = data.description or data.descriere or ""
        loc = data.location_name or data.locatie or ""
        dt = data.event_date or data.data

        with get_db_cursor() as cur:
            cur.execute(
                f"""
                INSERT INTO events (
                    organizer_id, title, descriere, locatie, data,
                    category, description, location_name,
                    latitude, longitude, event_date, schedule_text, social_type,
                    energy_level, dopamine_tip, external_url, max_participants, status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING {ADMIN_EVENT_COLUMNS}
                """,
                (
                    organizer_id,
                    data.title,
                    desc,
                    loc,
                    dt,
                    data.category,
                    desc,
                    loc,
                    data.latitude,
                    data.longitude,
                    dt,
                    data.schedule_text,
                    data.social_type,
                    data.energy_level,
                    data.dopamine_tip,
                    data.external_url,
                    data.max_participants,
                    event_status,
                ),
            )
            row = dict(cur.fetchone())
            row["participants_count"] = 0
            return row

    def update_event(self, event_id: int, data: EventUpdate) -> Optional[dict]:
        fields = {k: v for k, v in data.model_dump().items() if v is not None}
        if not fields:
            return self.get_event_by_id(event_id)
        set_clause = ", ".join(f"{k} = %s" for k in fields)
        with get_db_cursor() as cur:
            cur.execute(
                f"UPDATE events SET {set_clause} WHERE id = %s RETURNING {ADMIN_EVENT_COLUMNS}",
                list(fields.values()) + [event_id],
            )
            row = cur.fetchone()
            if not row:
                return None
            res = dict(row)
            res["participants_count"] = self.count_active_registrations(event_id)
            return res

    def get_event_by_id(self, event_id: int) -> Optional[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                f"SELECT {ADMIN_EVENT_COLUMNS} FROM events WHERE id = %s",
                (event_id,),
            )
            row = cur.fetchone()
            return dict(row) if row else None

    def get_events_by_organizer(self, organizer_id: int) -> list[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT e.id, e.organizer_id, e.title,
                       COALESCE(e.descriere, e.description, '') AS descriere,
                       COALESCE(e.locatie, e.location_name, '') AS locatie,
                       COALESCE(e.data, e.event_date) AS data,
                       e.category,
                       COALESCE(e.description, e.descriere, '') AS description,
                       COALESCE(e.location_name, e.locatie, '') AS location_name,
                       e.latitude, e.longitude,
                       COALESCE(e.event_date, e.data) AS event_date,
                       e.schedule_text, e.social_type,
                       e.energy_level, e.dopamine_tip, e.external_url, e.max_participants, e.status,
                       e.qr_token::text AS qr_token,
                       COUNT(r.id) FILTER (WHERE r.status IN ('registered', 'attended')) AS participants_count
                FROM events e
                LEFT JOIN event_registrations r ON r.event_id = e.id
                WHERE e.organizer_id = %s
                GROUP BY e.id
                ORDER BY e.created_at DESC
                """,
                (organizer_id,),
            )
            return [dict(row) for row in cur.fetchall()]

    def get_pending_events(self) -> list[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                f"""
                SELECT {ADMIN_EVENT_COLUMNS}
                FROM events
                WHERE status = 'pending'
                ORDER BY created_at DESC
                """
            )
            return [dict(row) for row in cur.fetchall()]

    def get_user_proposals(self, user_id: int) -> list[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                f"""
                SELECT {PUBLIC_EVENT_COLUMNS}
                FROM events
                WHERE organizer_id = %s
                ORDER BY created_at DESC
                """,
                (user_id,),
            )
            return [dict(row) for row in cur.fetchall()]

    def update_event_status(self, event_id: int, new_status: str) -> Optional[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                f"""
                UPDATE events
                SET status = %s
                WHERE id = %s
                RETURNING {ADMIN_EVENT_COLUMNS}
                """,
                (new_status, event_id),
            )
            row = cur.fetchone()
            return dict(row) if row else None

    def count_active_registrations(self, event_id: int) -> int:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*) AS cnt
                FROM event_registrations
                WHERE event_id = %s AND status IN ('registered', 'attended')
                """,
                (event_id,),
            )
            return cur.fetchone()["cnt"]

    def get_registration(self, event_id: int, user_id: int) -> Optional[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT id, event_id, user_id, status, registered_at
                FROM event_registrations
                WHERE event_id = %s AND user_id = %s
                """,
                (event_id, user_id),
            )
            row = cur.fetchone()
            return dict(row) if row else None

    def upsert_registration(self, event_id: int, user_id: int) -> dict:
        with get_db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO event_registrations (event_id, user_id, status, registered_at)
                VALUES (%s, %s, 'registered', NOW())
                ON CONFLICT (event_id, user_id) DO UPDATE SET
                    status = 'registered',
                    registered_at = NOW()
                RETURNING id, event_id, status, registered_at
                """,
                (event_id, user_id),
            )
            reg = dict(cur.fetchone())
            cur.execute(
                """
                SELECT title,
                       COALESCE(location_name, locatie, '') AS location_name,
                       schedule_text,
                       COALESCE(event_date, data) AS event_date
                FROM events
                WHERE id = %s
                """,
                (event_id,),
            )
            ev = cur.fetchone()
            return {
                "id": reg["id"],
                "event_id": reg["event_id"],
                "event_title": ev["title"],
                "location_name": ev["location_name"],
                "schedule_text": ev["schedule_text"],
                "event_date": ev["event_date"],
                "status": reg["status"],
                "registered_at": reg["registered_at"],
            }

    def cancel_registration(self, event_id: int, user_id: int) -> bool:
        with get_db_cursor() as cur:
            cur.execute(
                """
                UPDATE event_registrations
                SET status = 'canceled'
                WHERE event_id = %s AND user_id = %s AND status = 'registered'
                """,
                (event_id, user_id),
            )
            return cur.rowcount > 0

    def get_user_registrations(self, user_id: int) -> list[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT r.id, r.event_id, e.title AS event_title,
                       COALESCE(e.location_name, e.locatie, '') AS location_name,
                       e.schedule_text,
                       COALESCE(e.event_date, e.data) AS event_date,
                       r.status, r.registered_at
                FROM event_registrations r
                JOIN events e ON e.id = r.event_id
                WHERE r.user_id = %s AND r.status != 'canceled'
                ORDER BY r.registered_at DESC
                """,
                (user_id,),
            )
            return [dict(row) for row in cur.fetchall()]

    def delete_event(self, event_id: int) -> bool:
        with get_db_cursor() as cur:
            cur.execute("DELETE FROM events WHERE id = %s", (event_id,))
            return cur.rowcount > 0