from fastapi import HTTPException, status
from domain.enums import UserRole
from domain.letter import LetterCreate, LetterUpdate, LetterOut
from domain.user import UserOut
from repositories.letter_repository import LetterRepository
from repositories.user_repository import UserRepository


class AdminService:
    def __init__(self, user_repo: UserRepository, letter_repo: LetterRepository):
        self.user_repo = user_repo
        self.letter_repo = letter_repo

    def get_all_letters(self) -> list[LetterOut]:
        letters = self.letter_repo.get_all()
        return [LetterOut(**l.model_dump()) for l in letters]

    def create_letter(self, data: LetterCreate) -> LetterOut:
        letter = self.letter_repo.create(data)
        return LetterOut(**letter.model_dump())

    def update_letter(self, letter_id: int, data: LetterUpdate) -> LetterOut:
        letter = self.letter_repo.update(letter_id, data)
        if not letter:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scrisoarea nu a fost găsită")
        return LetterOut(**letter.model_dump())

    def delete_letter(self, letter_id: int) -> dict:
        if not self.letter_repo.delete(letter_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scrisoarea nu a fost găsită")
        return {"message": "Scrisoarea a fost ștearsă"}

    def search_users(self, username: str) -> list[UserOut]:
        users = self.user_repo.search_by_username(username)
        return [UserOut(**u.model_dump()) for u in users]

    def set_user_role(self, user_id: int, role: UserRole) -> UserOut:
        if role == UserRole.SUPERADMIN:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Nu se poate atribui rolul de superadmin")
        updated = self.user_repo.update_role(user_id, role)
        if not updated:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Utilizator negăsit sau protejat")
        return UserOut(**updated.model_dump())