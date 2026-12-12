from fastapi import HTTPException, status
from core.security import hash_password, verify_password, create_access_token
from domain.user import User, UserCreate, UserLogin, PasswordChange, UserOut, TokenResponse
from repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    def register(self, data: UserCreate) -> TokenResponse:
        if self.user_repo.get_by_username(data.username):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username-ul este deja folosit")
        if self.user_repo.get_by_mail(data.mail):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email-ul este deja înregistrat")

        user = self.user_repo.create(
            username=data.username,
            mail=data.mail,
            hashed_password=hash_password(data.parola)
        )
        token = create_access_token(user.id, user.role)
        return TokenResponse(access_token=token, user=UserOut(**user.model_dump()))

    def login(self, data: UserLogin) -> TokenResponse:
        user = self.user_repo.get_by_username(data.username)
        if not user or not verify_password(data.parola, user.parola):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Username sau parolă incorectă")

        token = create_access_token(user.id, user.role)
        return TokenResponse(access_token=token, user=UserOut(**user.model_dump()))

    def change_password(self, current_user: User, data: PasswordChange) -> dict:
        if not verify_password(data.old_password, current_user.parola):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Parola veche este incorectă")

        self.user_repo.update_password(current_user.id, hash_password(data.new_password))
        return {"message": "Parola a fost actualizată cu succes"}