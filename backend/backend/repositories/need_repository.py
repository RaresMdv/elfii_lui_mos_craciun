from fastapi import HTTPException, status
from core.database import get_db_cursor
from domain.need import NeedCreate, NeedOut, NeedUpdate


class NeedRepository:
    def get_all(self) -> list[NeedOut]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT n.id, n.titlu, n.categorie, n.descriere,
                       n.cantitate_necesara, n.cantitate_donata,
                       n.letter_id, l.nume AS letter_nume, n.created_at
                FROM needs n
                LEFT JOIN letters l ON l.id = n.letter_id
                ORDER BY (n.cantitate_donata >= n.cantitate_necesara) ASC, n.id DESC
                """
            )
            return [NeedOut(**row) for row in cur.fetchall()]

    def create(self, data: NeedCreate) -> NeedOut:
        with get_db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO needs (titlu, categorie, descriere, cantitate_necesara, letter_id)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (data.titlu, data.categorie, data.descriere, data.cantitate_necesara, data.letter_id),
            )
            new_id = cur.fetchone()["id"]
        return self.get_by_id(new_id)

    def get_by_id(self, need_id: int) -> NeedOut:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT n.id, n.titlu, n.categorie, n.descriere,
                       n.cantitate_necesara, n.cantitate_donata,
                       n.letter_id, l.nume AS letter_nume, n.created_at
                FROM needs n
                LEFT JOIN letters l ON l.id = n.letter_id
                WHERE n.id = %s
                """,
                (need_id,),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Necesitatea nu există.")
            return NeedOut(**row)

    def update(self, need_id: int, data: NeedUpdate) -> NeedOut:
        fields = data.model_dump(exclude_unset=True)
        if not fields:
            return self.get_by_id(need_id)
        set_clause = ", ".join(f"{k} = %s" for k in fields)
        values = list(fields.values()) + [need_id]
        with get_db_cursor() as cur:
            cur.execute(f"UPDATE needs SET {set_clause} WHERE id = %s RETURNING id", values)
            if not cur.fetchone():
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Necesitatea nu există.")
        return self.get_by_id(need_id)

    def delete(self, need_id: int) -> None:
        with get_db_cursor() as cur:
            cur.execute("DELETE FROM needs WHERE id = %s RETURNING id", (need_id,))
            if not cur.fetchone():
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Necesitatea nu există.")

    def donate(self, need_id: int, cantitate: int) -> NeedOut:
        with get_db_cursor() as cur:
            cur.execute(
                """
                UPDATE needs
                SET cantitate_donata = LEAST(cantitate_necesara, cantitate_donata + %s)
                WHERE id = %s
                RETURNING id
                """,
                (cantitate, need_id),
            )
            if not cur.fetchone():
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Necesitatea nu există.")
        return self.get_by_id(need_id)