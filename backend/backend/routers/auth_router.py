from fastapi import APIRouter, Depends
from core.security import get_current_user
from domain.user import User, UserCreate, UserLogin, PasswordChange, UserOut, TokenResponse
from repositories.user_repository import UserRepository
from services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth & Profil"])


def get_auth_service() -> AuthService:
    return AuthService(UserRepository())


@router.post("/register", response_model=TokenResponse)
def register(data: UserCreate, service: AuthService = Depends(get_auth_service)):
    return service.register(data)


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, service: AuthService = Depends(get_auth_service)):
    return service.login(data)


@router.get("/me", response_model=UserOut)
def get_profile(current_user: User = Depends(get_current_user)):
    return UserOut(**current_user.model_dump())


@router.patch("/password")
def change_password(
    data: PasswordChange,
    current_user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service)
):
    return service.change_password(current_user, data)