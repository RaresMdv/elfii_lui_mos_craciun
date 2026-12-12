import logging

import psycopg2
from psycopg2 import sql

from core.database import get_db_cursor

logger = logging.getLogger("uvicorn.error")

OLD_ROLE = "receptioner"
NEW_ROLE = "receptionist"


def remove_moderator_role() -> None:
    """Rolul 'moderator' a fost eliminat: conturile care îl aveau devin elfi ('user'). Idempotent."""
    try:
        with get_db_cursor() as cur:
            cur.execute("SELECT to_regclass('public.users') AS t")
            if not cur.fetchone()["t"]:
                return
            cur.execute("UPDATE users SET role = 'user' WHERE role::text = 'moderator'")
            if cur.rowcount:
                logger.info("Rol 'moderator' eliminat: %s utilizator(i) au devenit elfi", cur.rowcount)
    except psycopg2.Error as e:
        logger.warning("Nu am putut elimina rolul 'moderator': %s", e)


def rename_receptioner_role() -> None:
    """
    Redenumește rolul 'receptioner' -> 'receptionist' în baza de date (idempotent).
    Acoperă ambele variante de schemă: users.role ca ENUM Postgres sau ca text (cu sau fără CHECK).
    """
    try:
        # 1) ENUM Postgres: redenumim eticheta (păstrează toate rândurile existente)
        with get_db_cursor() as cur:
            cur.execute("SELECT DISTINCT t.typname FROM pg_enum e JOIN pg_type t ON t.oid = e.enumtypid WHERE e.enumlabel = %s", (OLD_ROLE,))
            for row in cur.fetchall():
                cur.execute(
                    sql.SQL("ALTER TYPE {} RENAME VALUE %s TO %s").format(sql.Identifier(row["typname"])),
                    (OLD_ROLE, NEW_ROLE),
                )

        # 2) Coloană text: scoatem CHECK-urile care menționează vechea valoare, actualizăm rândurile, le recreăm.
        #    Totul într-o singură tranzacție: ori se aplică complet, ori deloc.
        with get_db_cursor() as cur:
            cur.execute("SELECT to_regclass('public.users') AS t")
            if not cur.fetchone()["t"]:
                return
            cur.execute(
                """
                SELECT conname, pg_get_constraintdef(oid) AS definition
                FROM pg_constraint
                WHERE conrelid = 'public.users'::regclass AND contype = 'c'
                  AND position(%s in pg_get_constraintdef(oid)) > 0
                """,
                (OLD_ROLE,),
            )
            checks = cur.fetchall()
            for c in checks:
                cur.execute(sql.SQL("ALTER TABLE users DROP CONSTRAINT {}").format(sql.Identifier(c["conname"])))
            cur.execute("UPDATE users SET role = %s WHERE role::text = %s", (NEW_ROLE, OLD_ROLE))
            if cur.rowcount:
                logger.info("Rol redenumit: %s utilizator(i) %s -> %s", cur.rowcount, OLD_ROLE, NEW_ROLE)
            for c in checks:
                cur.execute(
                    sql.SQL("ALTER TABLE users ADD CONSTRAINT {} ").format(sql.Identifier(c["conname"]))
                    + sql.SQL(c["definition"].replace(OLD_ROLE, NEW_ROLE))
                )
    except psycopg2.Error as e:
        logger.warning("Nu am putut redenumi rolul %s -> %s: %s", OLD_ROLE, NEW_ROLE, e)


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

    remove_moderator_role()
    rename_receptioner_role()
