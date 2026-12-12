from typing import Optional
from core.database import get_db_cursor
from domain.enums import UserRole
from domain.user import User


class UserRepository:
    def create(self, username: str, mail: str, hashed_password: str, role: UserRole = UserRole.USER) -> User:
        with get_db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO users (username, mail, parola, role)
                VALUES (%s, %s, %s, %s)
                RETURNING id, username, mail, parola, role
                """,
                (username, mail, hashed_password, role.value)
            )
            row = cur.fetchone()
            return User(**row)

    def get_by_id(self, user_id: int) -> Optional[User]:
        with get_db_cursor() as cur:
            cur.execute("SELECT id, username, mail, parola, role FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
            return User(**row) if row else None

    def get_by_username(self, username: str) -> Optional[User]:
        with get_db_cursor() as cur:
            cur.execute("SELECT id, username, mail, parola, role FROM users WHERE username = %s", (username,))
            row = cur.fetchone()
            return User(**row) if row else None

    def get_by_mail(self, mail: str) -> Optional[User]:
        with get_db_cursor() as cur:
            cur.execute("SELECT id, username, mail, parola, role FROM users WHERE mail = %s", (mail,))
            row = cur.fetchone()
            return User(**row) if row else None

    def update_password(self, user_id: int, new_hashed_password: str) -> bool:
        with get_db_cursor() as cur:
            cur.execute("UPDATE users SET parola = %s WHERE id = %s", (new_hashed_password, user_id))
            return cur.rowcount > 0

    def search_by_username(self, query: str) -> list[User]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                SELECT id, username, mail, parola, role
                FROM users
                WHERE username ILIKE %s AND role != 'superadmin'
                ORDER BY username ASC
                """,
                (f"%{query}%",)
            )
            return [User(**row) for row in cur.fetchall()]

    def update_role(self, user_id: int, role: UserRole) -> Optional[User]:
        with get_db_cursor() as cur:
            cur.execute(
                """
                UPDATE users SET role = %s
                WHERE id = %s AND role != 'superadmin'
                RETURNING id, username, mail, parola, role
                """,
                (role.value, user_id)
            )
            row = cur.fetchone()
            return User(**row) if row else None