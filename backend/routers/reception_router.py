from fastapi import APIRouter, Depends
from core.security import require_receptionist
from domain.letter import ReceptionOrderOut, ReceptionAction
from domain.user import User
from repositories.letter_repository import LetterRepository
from services.reception_service import ReceptionService

router = APIRouter(prefix="/receptionist", tags=["Receptionist"])

def get_reception_service() -> ReceptionService:
    return ReceptionService(LetterRepository())

@router.get("/orders", response_model=list[ReceptionOrderOut])
def get_orders(
    _: User = Depends(require_receptionist),
    service: ReceptionService = Depends(get_reception_service)
):
    return service.list_orders()

@router.patch("/orders/{letter_id}")
def update_order_status(
    letter_id: int,
    data: ReceptionAction,
    _: User = Depends(require_receptionist),
    service: ReceptionService = Depends(get_reception_service)
):
    return service.process_order(letter_id, data.action)