from typing import Optional
from fastapi import APIRouter, Depends, Query
from core.security import get_current_user
from domain.event import EventCategory, EventOut, UserProfileIn, UserProfileOut
from domain.user import User
from repositories.event_repository import EventRepository
from services.recommendation_service import RecommendationService

router = APIRouter(tags=["Profil Psihologic & Recomandări"])


def get_recommendation_service() -> RecommendationService:
    return RecommendationService(EventRepository())


@router.put("/profile/psychology", response_model=UserProfileOut)
def save_psychology_profile(
    data: UserProfileIn,
    current_user: User = Depends(get_current_user),
    service: RecommendationService = Depends(get_recommendation_service),
):
    return service.save_profile(current_user.id, data)


@router.get("/profile/psychology", response_model=UserProfileOut)
def get_my_psychology_profile(
    current_user: User = Depends(get_current_user),
    service: RecommendationService = Depends(get_recommendation_service),
):
    return service.get_profile(current_user.id)


@router.get("/events/recommended", response_model=list[EventOut])
def get_recommended_events(
    lat: Optional[float] = Query(None, ge=-90, le=90, description="Latitudinea utilizatorului"),
    lng: Optional[float] = Query(None, ge=-180, le=180, description="Longitudinea utilizatorului"),
    radius_km: Optional[float] = Query(None, gt=0, le=500, description="Raza de căutare în km"),
    category: Optional[EventCategory] = Query(None, description="Filtru opțional după categorie"),
    current_user: User = Depends(get_current_user),
    service: RecommendationService = Depends(get_recommendation_service),
):
    return service.list_events(
        lat=lat,
        lng=lng,
        radius_km=radius_km,
        category=category,
        user_id=current_user.id,
    )


@router.get("/events/nearby", response_model=list[EventOut])
def get_nearby_events(
    lat: Optional[float] = Query(None, ge=-90, le=90),
    lng: Optional[float] = Query(None, ge=-180, le=180),
    radius_km: Optional[float] = Query(None, gt=0, le=500),
    category: Optional[EventCategory] = Query(None),
    service: RecommendationService = Depends(get_recommendation_service),
):
    return service.list_events(lat=lat, lng=lng, radius_km=radius_km, category=category)