
import sys
sys.path.append("backend")

from core.database import get_db_cursor
from domain.letter import LetterCreate
from repositories.letter_repository import LetterRepository
from services.letter_service import LetterService
from services.reception_service import ReceptionService

repo = LetterRepository()
ls = LetterService(repo)
rs = ReceptionService(repo)

with get_db_cursor() as cur:
    cur.execute(
        """
        INSERT INTO users (username, mail, parola)
        VALUES (%s, %s, %s)
        ON CONFLICT (username) DO UPDATE SET username = EXCLUDED.username
        RETURNING id
        """,
        ("test_b2", "test_b2@mail.ro", "x"),
    )
    uid = cur.fetchone()["id"]

letter = repo.create(LetterCreate(nume="Mihai", varsta=9, gen="M", descriere="Bicicleta"))
print("1. Creat:", letter.id)
print("2. Paginat (total disponibile):", ls.get_letters_page(1, 9).total)

claimed = ls.claim_letter(letter.id, uid)
print("3. Claimed, expira la:", claimed.expires_at)
print("4. Comenzi la receptie:", len(rs.list_orders()))
print("5. Acceptat:", rs.process_order(letter.id, "accepted"))

repo.delete(letter.id)
with get_db_cursor() as cur:
    cur.execute("DELETE FROM users WHERE id = %s", (uid,))
print("6. Curatat cu succes!")