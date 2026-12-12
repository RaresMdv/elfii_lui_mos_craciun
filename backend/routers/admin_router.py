from fastapi import APIRouter, Depends
from core.security import require_superadmin
from domain.letter import LetterCreate, LetterUpdate, LetterOut
from domain.user import User, RoleUpdate, UserOut
from repositories.letter_repository import LetterRepository
from repositories.user_repository import UserRepository
from services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["Admin"])


def get_admin_service() -> AdminService:
    return AdminService(UserRepository(), LetterRepository())


@router.get("/letters", response_model=list[LetterOut])
def list_all_letters(
    _: User = Depends(require_superadmin),
    service: AdminService = Depends(get_admin_service)
):
    return service.get_all_letters()


@router.post("/letters", response_model=LetterOut)
def create_letter(
    data: LetterCreate,
    _: User = Depends(require_superadmin),
    service: AdminService = Depends(get_admin_service)
):
    return service.create_letter(data)


@router.put("/letters/{letter_id}", response_model=LetterOut)
def update_letter(
    letter_id: int,
    data: LetterUpdate,
    _: User = Depends(require_superadmin),
    service: AdminService = Depends(get_admin_service)
):
    return service.update_letter(letter_id, data)


@router.delete("/letters/{letter_id}")
def delete_letter(
    letter_id: int,
    _: User = Depends(require_superadmin),
    service: AdminService = Depends(get_admin_service)
):
    return service.delete_letter(letter_id)


@router.get("/users/search", response_model=list[UserOut])
def search_users(
    username: str = "",
    _: User = Depends(require_superadmin),
    service: AdminService = Depends(get_admin_service)
):
    return service.search_users(username)


@router.patch("/users/{user_id}/role", response_model=UserOut)
def change_user_role(
    user_id: int,
    data: RoleUpdate,
    _: User = Depends(require_superadmin),
    service: AdminService = Depends(get_admin_service)
):
    return service.set_user_role(user_id, data.role)