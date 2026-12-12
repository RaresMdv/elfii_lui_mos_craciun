from typing import Optional
from core.database import get_db_cursor
from domain.event import EventCreate, UserProfileIn


class EventRepository:
    def delete_expired_events(self) -> int:
        with get_db_cursor() as cur:
            cur.execute(
                """
                DELETE FROM events
                WHERE event_date IS NOT NULL
                  AND event_date < NOW()
                """
            )
            return cur.rowcount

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
                    data.preferred_categories,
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

    def get_active_events(self, category: Optional[str] = None) -> list[dict]:
        with get_db_cursor() as cur:
            if category:
                cur.execute(
                    """
                    SELECT id, organizer_id, title, category, description, location_name,
                           latitude, longitude, event_date, schedule_text, social_type,
                           energy_level, dopamine_tip, external_url, max_participants, status
                    FROM events
                    WHERE category = %s AND status = 'approved'
                    ORDER BY event_date ASC NULLS LAST, id ASC
                    """,
                    (category,),
                )
            else:
                cur.execute(
                    """
                    SELECT id, organizer_id, title, category, description, location_name,
                           latitude, longitude, event_date, schedule_text, social_type,
                           energy_level, dopamine_tip, external_url, max_participants, status
                    FROM events
                    WHERE status = 'approved'
                    ORDER BY event_date ASC NULLS LAST, id ASC
                    """
                )
            return [dict(row) for row in cur.fetchall()]

    def create_event(self, organizer_id: int, data: EventCreate, event_status: str = "approved") -> dict:
        with get_db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO events (
                    organizer_id, title, category, description, location_name,
                    latitude, longitude, event_date, schedule_text, social_type,
                    energy_level, dopamine_tip, external_url, max_participants, status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id, organizer_id, title, category, description, location_name,
                          latitude, longitude, event_date, schedule_text, social_type,
                          energy_level, dopamine_tip, external_url, max_participants, status,
                          qr_token::text AS qr_token
                """,
                (
                    organizer_id,
                    data.title,
                    data.category,
                    data.description,
                    data.location_name,
                    data.latitude,
                    data.longitude,
                    data.event_date,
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

    def get_event_by_id(self, event_id: int) -> Optional[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT id, organizer_id, title, category, description, location_name,
                       latitude, longitude, event_date, schedule_text, social_type,
                       energy_level, dopamine_tip, external_url, max_participants, status,
                       qr_token::text AS qr_token
                FROM events
                WHERE id = %s
                """,
                (event_id,),
            )
            row = cur.fetchone()
            return dict(row) if row else None

    def get_events_by_organizer(self, organizer_id: int) -> list[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT e.id, e.organizer_id, e.title, e.category, e.description, e.location_name,
                       e.latitude, e.longitude, e.event_date, e.schedule_text, e.social_type,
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
                """
                SELECT id, organizer_id, title, category, description, location_name,
                       latitude, longitude, event_date, schedule_text, social_type,
                       energy_level, dopamine_tip, external_url, max_participants, status,
                       qr_token::text AS qr_token
                FROM events
                WHERE status = 'pending'
                ORDER BY created_at DESC
                """
            )
            return [dict(row) for row in cur.fetchall()]

    def get_user_proposals(self, user_id: int) -> list[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT id, organizer_id, title, category, description, location_name,
                       latitude, longitude, event_date, schedule_text, social_type,
                       energy_level, dopamine_tip, external_url, max_participants, status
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
                """
                UPDATE events
                SET status = %s
                WHERE id = %s
                RETURNING id, organizer_id, title, category, description, location_name,
                          latitude, longitude, event_date, schedule_text, social_type,
                          energy_level, dopamine_tip, external_url, max_participants, status,
                          qr_token::text AS qr_token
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
                "SELECT title, location_name, schedule_text, event_date FROM events WHERE id = %s",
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
                SELECT r.id, r.event_id, e.title AS event_title, e.location_name,
                       e.schedule_text, e.event_date, r.status, r.registered_at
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