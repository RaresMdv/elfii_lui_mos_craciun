from typing import Optional
from core.database import get_db_cursor


class MemoryRepository:
    def get_event_by_qr_token(self, qr_token: str) -> Optional[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT id, title, category, location_name, latitude, longitude, event_date
                FROM events
                WHERE qr_token::text = %s AND status = 'approved'
                """,
                (qr_token,),
            )
            row = cur.fetchone()
            return dict(row) if row else None

    def get_memory_by_user_and_event(self, user_id: int, event_id: int) -> Optional[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT id, user_id, event_id, event_title, event_category,
                       location_name, latitude, longitude, personal_note, visited_at
                FROM memories
                WHERE user_id = %s AND event_id = %s
                """,
                (user_id, event_id),
            )
            row = cur.fetchone()
            return dict(row) if row else None

    def record_checkin_and_memory(
        self,
        user_id: int,
        event: dict,
        personal_note: Optional[str] = None,
    ) -> dict:
        with get_db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO event_registrations (event_id, user_id, status, registered_at)
                VALUES (%s, %s, 'attended', NOW())
                ON CONFLICT (event_id, user_id) DO UPDATE SET
                    status = 'attended'
                """,
                (event["id"], user_id),
            )

            cur.execute(
                """
                INSERT INTO memories (
                    user_id, event_id, event_title, event_category,
                    location_name, latitude, longitude, personal_note, visited_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
                RETURNING id, user_id, event_id, event_title, event_category,
                          location_name, latitude, longitude, personal_note, visited_at
                """,
                (
                    user_id,
                    event["id"],
                    event["title"],
                    event["category"],
                    event["location_name"],
                    event["latitude"],
                    event["longitude"],
                    personal_note,
                ),
            )
            return dict(cur.fetchone())

    def get_user_memories(self, user_id: int) -> list[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT id, user_id, event_id, event_title, event_category,
                       location_name, latitude, longitude, personal_note, visited_at
                FROM memories
                WHERE user_id = %s
                ORDER BY visited_at DESC
                """,
                (user_id,),
            )
            return [dict(row) for row in cur.fetchall()]

    def update_memory_note(self, memory_id: int, user_id: int, personal_note: str) -> Optional[dict]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                UPDATE memories
                SET personal_note = %s
                WHERE id = %s AND user_id = %s
                RETURNING id, user_id, event_id, event_title, event_category,
                          location_name, latitude, longitude, personal_note, visited_at
                """,
                (personal_note, memory_id, user_id),
            )
            row = cur.fetchone()
            return dict(row) if row else None