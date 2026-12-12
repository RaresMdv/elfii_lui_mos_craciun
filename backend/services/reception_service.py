from fastapi import HTTPException, status
from domain.letter import ReceptionOrderOut
from repositories.letter_repository import LetterRepository

class ReceptionService:
    def __init__(self, repo: LetterRepository):
        self.repo = repo

    def list_orders(self) -> list[ReceptionOrderOut]:
        self.repo.release_expired_claims()
        return self.repo.get_claimed_orders()

    def process_order(self, letter_id: int, action: str) -> dict:
        self.repo.release_expired_claims()
        if action == "accepted":
            ok = self.repo.mark_completed(letter_id)
        elif action == "canceled":
            ok = self.repo.cancel_claim(letter_id)
        elif action == "extend":
            ok = self.repo.extend_claim(letter_id)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Acțiune invalidă (folosește 'accepted', 'canceled' sau 'extend')"
            )

        if not ok:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Comanda nu există sau a expirat deja"
            )
        return {"message": f"Starea comenzii #{letter_id} a fost actualizată la {action}"}