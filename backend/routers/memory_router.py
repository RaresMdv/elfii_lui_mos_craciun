from fastapi import APIRouter, Depends
from core.security import get_current_user
from domain.memory import MemoryNoteUpdate, MemoryOut, MemoryStatsOut, QRScanRequest
from domain.user import User
from repositories.memory_repository import MemoryRepository
from services.memory_service import MemoryService

router = APIRouter(prefix="/memories", tags=["Scanare QR & Amintiri"])


def get_memory_service() -> MemoryService:
    return MemoryService(MemoryRepository())


@router.post("/scan", response_model=MemoryOut)
def scan_event_qr(
    data: QRScanRequest,
    current_user: User = Depends(get_current_user),
    service: MemoryService = Depends(get_memory_service),
):
    return service.scan_qr_and_save_memory(current_user.id, data)


@router.get("/me", response_model=list[MemoryOut])
def get_my_memories(
    current_user: User = Depends(get_current_user),
    service: MemoryService = Depends(get_memory_service),
):
    return service.get_my_memories(current_user.id)


@router.get("/stats", response_model=MemoryStatsOut)
def get_my_memory_stats(
    current_user: User = Depends(get_current_user),
    service: MemoryService = Depends(get_memory_service),
):
    return service.get_my_stats(current_user.id)


@router.patch("/{memory_id}/note", response_model=MemoryOut)
def update_memory_note(
    memory_id: int,
    data: MemoryNoteUpdate,
    current_user: User = Depends(get_current_user),
    service: MemoryService = Depends(get_memory_service),
):
    return service.update_note(memory_id, current_user.id, data.personal_note)