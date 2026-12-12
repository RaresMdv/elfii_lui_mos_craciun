from core.database import get_db_cursor


def ensure_schema() -> None:
    """Creează și actualizează automat tabelele la pornire (idempotent)."""
    with get_db_cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id               SERIAL PRIMARY KEY,
                organizer_id     INTEGER REFERENCES users(id) ON DELETE SET NULL,
                title            VARCHAR(150) NOT NULL,
                descriere        TEXT,
                locatie          VARCHAR(200),
                data             TIMESTAMPTZ,
                category         VARCHAR(50) NOT NULL DEFAULT 'miscare',
                description      TEXT,
                location_name    VARCHAR(200),
                latitude         DOUBLE PRECISION,
                longitude        DOUBLE PRECISION,
                event_date       TIMESTAMPTZ,
                schedule_text    VARCHAR(120),
                social_type      VARCHAR(30) NOT NULL DEFAULT 'solo',
                energy_level     VARCHAR(20) NOT NULL DEFAULT 'medium',
                dopamine_tip     TEXT,
                external_url     TEXT,
                max_participants INTEGER,
                status           VARCHAR(20) NOT NULL DEFAULT 'approved',
                qr_token         UUID NOT NULL DEFAULT gen_random_uuid(),
                created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )

        # 1. Adaugă mai întâi toate coloanele lipsă
        add_column_statements = [
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS organizer_id INTEGER REFERENCES users(id) ON DELETE SET NULL",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS descriere TEXT",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS locatie VARCHAR(200)",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS data TIMESTAMPTZ",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS category VARCHAR(50) NOT NULL DEFAULT 'miscare'",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS description TEXT",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS location_name VARCHAR(200)",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS latitude DOUBLE PRECISION",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS longitude DOUBLE PRECISION",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS event_date TIMESTAMPTZ",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS schedule_text VARCHAR(120)",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS social_type VARCHAR(30) NOT NULL DEFAULT 'solo'",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS energy_level VARCHAR(20) NOT NULL DEFAULT 'medium'",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS dopamine_tip TEXT",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS external_url TEXT",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS max_participants INTEGER",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS status VARCHAR(20) NOT NULL DEFAULT 'approved'",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS qr_token UUID NOT NULL DEFAULT gen_random_uuid()",
            "ALTER TABLE events ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()",
        ]
        for stmt in add_column_statements:
            cur.execute(stmt)

        # 2. Elimină constrângerile NOT NULL (după ce coloanele există sigur)
        drop_not_null_statements = [
            "ALTER TABLE events ALTER COLUMN descriere DROP NOT NULL",
            "ALTER TABLE events ALTER COLUMN locatie DROP NOT NULL",
            "ALTER TABLE events ALTER COLUMN data DROP NOT NULL",
            "ALTER TABLE events ALTER COLUMN description DROP NOT NULL",
            "ALTER TABLE events ALTER COLUMN location_name DROP NOT NULL",
            "ALTER TABLE events ALTER COLUMN event_date DROP NOT NULL",
        ]
        for stmt in drop_not_null_statements:
            cur.execute(stmt)

        # 3. Sincronizează coloanele RO <-> EN pe rândurile existente
        cur.execute(
            """
            UPDATE events
            SET descriere     = COALESCE(descriere, description, ''),
                locatie       = COALESCE(locatie, location_name, ''),
                data          = COALESCE(data, event_date, created_at, NOW()),
                description   = COALESCE(description, descriere, ''),
                location_name = COALESCE(location_name, locatie, ''),
                event_date    = COALESCE(event_date, data)
            WHERE descriere IS NULL
               OR locatie IS NULL
               OR data IS NULL
               OR description IS NULL
               OR location_name IS NULL
               OR (event_date IS NULL AND data IS NOT NULL)
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id              INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
                energy_level         VARCHAR(20) NOT NULL,
                social_preference    VARCHAR(30) NOT NULL,
                preferred_categories TEXT[] NOT NULL DEFAULT '{}',
                stress_trigger       TEXT,
                dopamine_archetype   VARCHAR(80) NOT NULL,
                updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS event_registrations (
                id            SERIAL PRIMARY KEY,
                event_id      INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
                user_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                status        VARCHAR(20) NOT NULL DEFAULT 'registered',
                registered_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                UNIQUE (event_id, user_id)
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS memories (
                id             SERIAL PRIMARY KEY,
                user_id        INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                event_id       INTEGER REFERENCES events(id) ON DELETE SET NULL,
                event_title    VARCHAR(150) NOT NULL,
                event_category VARCHAR(50) NOT NULL DEFAULT 'miscare',
                location_name  VARCHAR(200),
                latitude       DOUBLE PRECISION,
                longitude      DOUBLE PRECISION,
                personal_note  TEXT,
                visited_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )