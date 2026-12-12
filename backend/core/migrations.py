from core.database import get_db_cursor


def ensure_schema() -> None:
    """Creează tabelele noi dacă lipsesc (idempotent, rulează la fiecare pornire)."""
    with get_db_cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id         SERIAL PRIMARY KEY,
                title      VARCHAR(150) NOT NULL,
                descriere  TEXT         NOT NULL,
                locatie    VARCHAR(200) NOT NULL,
                data       TIMESTAMPTZ  NOT NULL
            )
            """
        )
