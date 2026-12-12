import math
from datetime import timedelta
from fastapi import HTTPException, status
from domain.enums import LetterStatus
from domain.letter import Letter, LetterOut, PaginatedLetters
from repositories.letter_repository import LetterRepository

class LetterService:
    def __init__(self, repo: LetterRepository):
        self.repo = repo

    def _to_out(self, letter: Letter) -> LetterOut:
        expires_at = None
        if letter.status == LetterStatus.CLAIMED and letter.claimed_at:
            expires_at = letter.claimed_at + timedelta(days=3)
        return LetterOut(**letter.model_dump(), expires_at=expires_at)

    def get_letters_page(self, page: int = 1, limit: int = 9) -> PaginatedLetters:
        self.repo.release_expired_claims()
        items, total = self.repo.get_paginated_available(page, limit)
        total_pages = max(1, math.ceil(total / limit))
        return PaginatedLetters(
            items=[self._to_out(item) for item in items],
            total=total,
            page=page,
            limit=limit,
            total_pages=total_pages
        )

    def get_letter_details(self, letter_id: int) -> LetterOut:
        self.repo.release_expired_claims()
        letter = self.repo.get_by_id(letter_id)
        if not letter:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scrisoarea nu a fost găsită")
        return self._to_out(letter)

    def claim_letter(self, letter_id: int, user_id: int) -> LetterOut:
        self.repo.release_expired_claims()
        if self.repo.count_active_by_user(user_id) >= 3:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ai atins limita maximă de 3 scrisori rezervate simultan"
            )

        claimed = self.repo.claim_letter(letter_id, user_id)
        if not claimed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Scrisoarea nu mai este disponibilă"
            )
        return self._to_out(claimed)

    def get_user_letters(self, user_id: int) -> list[LetterOut]:
        self.repo.release_expired_claims()
        letters = self.repo.get_by_user(user_id)
        return [self._to_out(item) for item in letters]

    def cancel_letter(self, letter_id: int, user_id: int) -> dict:
        self.repo.release_expired_claims()
        if not self.repo.cancel_claim_by_user(letter_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Nu poți renunța: scrisoarea nu este rezervată de tine sau a fost deja livrată"
            )
        return {"message": "Ai renunțat la scrisoare. Ea este din nou disponibilă pe site."}
