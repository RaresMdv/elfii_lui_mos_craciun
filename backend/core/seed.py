from core.security import hash_password
from domain.enums import UserRole
from repositories.user_repository import UserRepository


def seed_superadmin() -> None:
    repo = UserRepository()
    if not repo.get_by_username("admin"):
        repo.create(
            username="admin",
            mail="admin@elfii.ro",
            hashed_password=hash_password("admin123"),
            role=UserRole.SUPERADMIN
        )