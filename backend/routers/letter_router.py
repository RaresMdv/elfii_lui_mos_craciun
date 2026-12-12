from fastapi import APIRouter, Depends, Query
from core.security import get_current_user
from domain.letter import LetterOut, PaginatedLetters
from domain.user import User
from repositories.letter_repository import LetterRepository
from services.letter_service import LetterService

router = APIRouter(prefix="/letters", tags=["Scrisori"])


def get_letter_service() -> LetterService:
    return LetterService(LetterRepository())


@router.get("", response_model=PaginatedLetters)
def list_letters(
    page: int = Query(1, ge=1),
    limit: int = Query(9, ge=1, le=50),
    service: LetterService = Depends(get_letter_service)
):
    return service.get_letters_page(page, limit)


@router.get("/my", response_model=list[LetterOut])
def my_letters(
    current_user: User = Depends(get_current_user),
    service: LetterService = Depends(get_letter_service)
):
    return service.get_user_letters(current_user.id)


@router.get("/{letter_id}", response_model=LetterOut)
def letter_details(letter_id: int, service: LetterService = Depends(get_letter_service)):
    return service.get_letter_details(letter_id)


@router.post("/{letter_id}/claim", response_model=LetterOut)
def claim_letter(
    letter_id: int,
    current_user: User = Depends(get_current_user),
    service: LetterService = Depends(get_letter_service)
):
    return service.claim_letter(letter_id, current_user.id)

@router.post("/{letter_id}/cancel")
def cancel_letter_claim(
    letter_id: int,
    current_user: User = Depends(get_current_user),
    service: LetterService = Depends(get_letter_service)
):
    return service.cancel_claim(letter_id, current_user.id)