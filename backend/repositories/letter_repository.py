from typing import Optional
from core.database import get_db_cursor
from domain.letter import Letter, LetterCreate, LetterUpdate, ReceptionOrderOut

class LetterRepository:
    def release_expired_claims(self) -> None:
        with get_db_cursor() as cur:
            cur.execute(
                """
                UPDATE letters
                SET status = 'unclaimed', user_id = NULL, claimed_at = NULL
                WHERE status = 'claimed'
                  AND claimed_at < NOW() - INTERVAL '3 days'
                """
            )

    def create(self, data: LetterCreate) -> Letter:
        with get_db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO letters (nume, varsta, gen, descriere, status)
                VALUES (%s, %s, %s, %s, 'unclaimed')
                RETURNING id, nume, varsta, gen, descriere, status, user_id, claimed_at
                """,
                (data.nume, data.varsta, data.gen, data.descriere)
            )
            return Letter(**cur.fetchone())

    def update(self, letter_id: int, data: LetterUpdate) -> Optional[Letter]:
        fields = {k: v for k, v in data.model_dump().items() if v is not None}
        if not fields:
            return self.get_by_id(letter_id)

        set_clause = ", ".join(f"{k} = %s" for k in fields)
        values = list(fields.values()) + [letter_id]

        with get_db_cursor() as cur:
            cur.execute(
                f"""
                UPDATE letters SET {set_clause}
                WHERE id = %s
                RETURNING id, nume, varsta, gen, descriere, status, user_id, claimed_at
                """,
                values
            )
            row = cur.fetchone()
            return Letter(**row) if row else None

    def delete(self, letter_id: int) -> bool:
        with get_db_cursor() as cur:
            cur.execute("DELETE FROM letters WHERE id = %s", (letter_id,))
            return cur.rowcount > 0

    def get_by_id(self, letter_id: int) -> Optional[Letter]:
        with get_db_cursor() as cur:
            cur.execute(
                "SELECT id, nume, varsta, gen, descriere, status, user_id, claimed_at FROM letters WHERE id = %s",
                (letter_id,)
            )
            row = cur.fetchone()
            return Letter(**row) if row else None

    def get_paginated_available(self, page: int, limit: int) -> tuple[list[Letter], int]:
        offset = (page - 1) * limit
        with get_db_cursor() as cur:
            cur.execute("SELECT COUNT(*) AS cnt FROM letters WHERE status = 'unclaimed'")
            total = cur.fetchone()["cnt"]

            cur.execute(
                """
                SELECT id, nume, varsta, gen, descriere, status, user_id, claimed_at
                FROM letters
                WHERE status = 'unclaimed'
                ORDER BY id ASC
                LIMIT %s OFFSET %s
                """,
                (limit, offset)
            )
            items = [Letter(**row) for row in cur.fetchall()]
            return items, total

    def count_active_by_user(self, user_id: int) -> int:
        with get_db_cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) AS cnt FROM letters WHERE user_id = %s AND status = 'claimed'",
                (user_id,)
            )
            return cur.fetchone()["cnt"]

    def get_by_user(self, user_id: int) -> list[Letter]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT id, nume, varsta, gen, descriere, status, user_id, claimed_at
                FROM letters
                WHERE user_id = %s AND status IN ('claimed', 'completed')
                ORDER BY claimed_at DESC
                """,
                (user_id,)
            )
            return [Letter(**row) for row in cur.fetchall()]

    def claim_letter(self, letter_id: int, user_id: int) -> Optional[Letter]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                UPDATE letters
                SET status = 'claimed', user_id = %s, claimed_at = NOW()
                WHERE id = %s AND status = 'unclaimed'
                RETURNING id, nume, varsta, gen, descriere, status, user_id, claimed_at
                """,
                (user_id, letter_id)
            )
            row = cur.fetchone()
            return Letter(**row) if row else None

    def get_claimed_orders(self) -> list[ReceptionOrderOut]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT l.id, l.nume, l.varsta, l.status, l.user_id, u.username, l.claimed_at
                FROM letters l
                LEFT JOIN users u ON l.user_id = u.id
                WHERE l.status = 'claimed'
                ORDER BY l.id ASC
                """
            )
            return [ReceptionOrderOut(**row) for row in cur.fetchall()]

    def mark_completed(self, letter_id: int) -> bool:
        with get_db_cursor() as cur:
            cur.execute(
                "UPDATE letters SET status = 'completed' WHERE id = %s AND status = 'claimed'",
                (letter_id,)
            )
            return cur.rowcount > 0

    def cancel_claim(self, letter_id: int) -> bool:
        with get_db_cursor() as cur:
            cur.execute(
                """
                UPDATE letters
                SET status = 'unclaimed', user_id = NULL, claimed_at = NULL
                WHERE id = %s AND status = 'claimed'
                """,
                (letter_id,)
            )
            return cur.rowcount > 0

    def get_all(self) -> list[Letter]:
        with get_db_cursor() as cur:
            cur.execute(
                "SELECT id, nume, varsta, gen, descriere, status, user_id, claimed_at FROM letters ORDER BY id ASC"
            )
            return [Letter(**row) for row in cur.fetchall()]

    def cancel_claim_by_user(self, letter_id: int, user_id: int) -> bool:
        """Elful renunță la propria rezervare; scrisoarea revine pe site."""
        with get_db_cursor() as cur:
            cur.execute(
                """
                UPDATE letters
                SET status = 'unclaimed', user_id = NULL, claimed_at = NULL
                WHERE id = %s AND user_id = %s AND status = 'claimed'
                """,
                (letter_id, user_id)
            )
            return cur.rowcount > 0

    def extend_claim(self, letter_id: int) -> bool:
        """Mută claimed_at cu 24h mai târziu => expirarea (claimed_at + 3 zile) se amână cu 24h."""
        with get_db_cursor() as cur:
            cur.execute(
                """
                UPDATE letters
                SET claimed_at = claimed_at + INTERVAL '24 hours'
                WHERE id = %s AND status = 'claimed'
                """,
                (letter_id,)
            )
            return cur.rowcount > 0
