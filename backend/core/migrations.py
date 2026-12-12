import psycopg2
from core.database import get_db_cursor


def ensure_schema() -> None:
    """Creează tabelele și coloanele noi dacă lipsesc (idempotent, rulează la pornire)."""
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
        cur.execute("ALTER TABLE letters ADD COLUMN IF NOT EXISTS image_url TEXT")
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS needs (
                id                  SERIAL PRIMARY KEY,
                titlu               VARCHAR(150) NOT NULL,
                categorie           VARCHAR(80)  NOT NULL DEFAULT 'Altele',
                descriere           TEXT         NOT NULL DEFAULT '',
                cantitate_necesara  INTEGER      NOT NULL DEFAULT 1 CHECK (cantitate_necesara >= 1),
                cantitate_donata    INTEGER      NOT NULL DEFAULT 0 CHECK (cantitate_donata >= 0),
                letter_id           INTEGER      NULL REFERENCES letters(id) ON DELETE SET NULL,
                created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
            )
            """
        )

    # Dacă coloana users.role folosește un tip ENUM în PostgreSQL, adăugăm 'moderator'
    try:
        with get_db_cursor() as cur:
            cur.execute("SELECT 1 FROM pg_type WHERE typname = 'user_role'")
            if cur.fetchone():
                cur.execute("ALTER TYPE user_role ADD VALUE IF NOT EXISTS 'moderator'")
    except psycopg2.Error:
        pass