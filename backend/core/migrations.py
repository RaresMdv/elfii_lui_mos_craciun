import psycopg2
from core.database import get_db_cursor


# Coloanele tabelei `events` folosite de aplicație
EVENT_COLUMNS = {"id", "title", "descriere", "locatie", "data", "data_sfarsit", "image_url", "created_at"}


def _event_columns(cur) -> dict[str, dict]:
    cur.execute(
        """
        SELECT column_name, is_nullable, column_default
        FROM information_schema.columns
        WHERE table_schema = current_schema() AND table_name = 'events'
        """
    )
    return {row["column_name"]: row for row in cur.fetchall()}


def _ensure_events_schema(cur) -> None:
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id            SERIAL PRIMARY KEY,
            title         VARCHAR(150) NOT NULL,
            descriere     TEXT         NOT NULL DEFAULT '',
            locatie       VARCHAR(200) NOT NULL DEFAULT '',
            data          TIMESTAMPTZ  NOT NULL,
            data_sfarsit  TIMESTAMPTZ  NULL,
            image_url     TEXT         NULL,
            created_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW()
        )
        """
    )
    # Bază creată de o versiune mai veche: adăugăm ce lipsește
    cur.execute("ALTER TABLE events ADD COLUMN IF NOT EXISTS descriere TEXT")
    cur.execute("ALTER TABLE events ADD COLUMN IF NOT EXISTS locatie VARCHAR(200)")
    cur.execute("ALTER TABLE events ADD COLUMN IF NOT EXISTS data TIMESTAMPTZ")
    cur.execute("ALTER TABLE events ADD COLUMN IF NOT EXISTS data_sfarsit TIMESTAMPTZ")
    cur.execute("ALTER TABLE events ADD COLUMN IF NOT EXISTS image_url TEXT")
    cur.execute("ALTER TABLE events ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ DEFAULT NOW()")

    columns = _event_columns(cur)

    # Tabela poate conține coloane din alte versiuni (ex. description / location_name / event_date).
    # Copiem valorile lor în coloanele folosite acum, fără să ștergem nimic.
    fallbacks = {
        "descriere": [c for c in ("description",) if c in columns] + ["''"],
        "locatie": [c for c in ("location_name",) if c in columns] + ["''"],
        "data": [c for c in ("event_date", "created_at") if c in columns] + ["NOW()"],
    }
    for col, sources in fallbacks.items():
        cur.execute(f"UPDATE events SET {col} = COALESCE({', '.join(sources)}) WHERE {col} IS NULL")

    # Coloanele străine aplicației care sunt NOT NULL fără valoare implicită ar bloca INSERT-urile
    for name, info in columns.items():
        if name not in EVENT_COLUMNS and info["is_nullable"] == "NO" and info["column_default"] is None:
            cur.execute(f'ALTER TABLE events ALTER COLUMN "{name}" DROP NOT NULL')

    cur.execute("ALTER TABLE events ALTER COLUMN descriere SET DEFAULT ''")
    cur.execute("ALTER TABLE events ALTER COLUMN locatie SET DEFAULT ''")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_events_data ON events (data)")


def ensure_schema() -> None:
    """Creează tabelele și coloanele noi dacă lipsesc (idempotent, rulează la pornire)."""
    with get_db_cursor() as cur:
        _ensure_events_schema(cur)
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