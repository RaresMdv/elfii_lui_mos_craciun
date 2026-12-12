from fastapi import APIRouter, Depends
from core.security import get_current_user, require_superadmin
from domain.need import NeedCreate, NeedDonate, NeedOut, NeedUpdate
from domain.user import User
from repositories.need_repository import NeedRepository

router = APIRouter(prefix="/needs", tags=["Necesități & Donații"])


def get_repo() -> NeedRepository:
    return NeedRepository()


@router.get("", response_model=list[NeedOut])
def list_needs(repo: NeedRepository = Depends(get_repo)):
    return repo.get_all()


@router.post("", response_model=NeedOut, status_code=201)
def create_need(
    data: NeedCreate,
    _: User = Depends(require_superadmin),
    repo: NeedRepository = Depends(get_repo),
):
    return repo.create(data)


@router.put("/{need_id}", response_model=NeedOut)
def update_need(
    need_id: int,
    data: NeedUpdate,
    _: User = Depends(require_superadmin),
    repo: NeedRepository = Depends(get_repo),
):
    return repo.update(need_id, data)


@router.delete("/{need_id}", status_code=204)
def delete_need(
    need_id: int,
    _: User = Depends(require_superadmin),
    repo: NeedRepository = Depends(get_repo),
):
    repo.delete(need_id)


@router.post("/{need_id}/donate", response_model=NeedOut)
def donate_need(
    need_id: int,
    payload: NeedDonate,
    _: User = Depends(get_current_user),
    repo: NeedRepository = Depends(get_repo),
):
    return repo.donate(need_id, payload.cantitate)