import math
from typing import Optional
from fastapi import HTTPException, status
from domain.event import EventOut, UserProfileIn, UserProfileOut
from repositories.event_repository import EventRepository

ARCHETYPE_META = {
    "Explorator Activ": (
        "Ai energie ridicată și îți reglezi cel mai bine dopamina prin mișcare fizică, natură și provocări cu progres vizibil.",
        "Începe dimineața cu 15 minute de lumină naturală și aplică regula celor 5 minute înainte de antrenament.",
    ),
    "Conector Comunitar": (
        "Îți iei energia din interacțiuni autentice față în față și din angajamente de grup la oră fixă.",
        "Programează-ți săptămânal o ieșire fixă cu un club local — angajamentul social bate inerția telefonului.",
    ),
    "Sprijin cu Impact": (
        "Te încarci din acțiuni concrete cu utilitate reală (helper's high), fără să cauți validare pe rețele sociale.",
        "Alege o acțiune de voluntariat recurentă unde vezi direct rezultatul muncii tale.",
    ),
    "Creator în Flow": (
        "Reduci cel mai eficient supra-stimularea digitală trecând de la consum pasiv la creație tangibilă.",
        "Lasă telefonul în altă cameră 15 minute înainte de o sesiune de desen, muzică sau lucru manual.",
    ),
    "Strateg Zen": (
        "Ai nevoie de liniște, stimulare cognitivă reală și obiective clare în ritmul tău.",
        "Împarte obiectivul zilei în 3 micro-victorii concrete și fă o pauză de 10 minute fără ecrane între ele.",
    ),
}

STRESS_CATEGORY_BONUS = {
    "screens": {"sport_natura", "creare", "miscare"},
    "burnout": {"creare", "sport_natura", "voluntariat"},
    "loneliness": {"comunitate", "voluntariat"},
    "boredom": {"mental", "sport_natura", "creare"},
    "anxiety": {"miscare", "sport_natura", "creare"},
}

ENERGY_ORDER = {"low": 0, "medium": 1, "high": 2}
SOCIAL_ORDER = {"solo": 0, "small_group": 1, "community": 2}


class RecommendationService:
    def __init__(self, repo: EventRepository):
        self.repo = repo

    @staticmethod
    def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        r = 6371.0
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        d_phi = math.radians(lat2 - lat1)
        d_lambda = math.radians(lon2 - lon1)
        a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
        return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)

    @staticmethod
    def _compute_archetype(data: UserProfileIn) -> str:
        cats = set(data.preferred_categories)
        if "voluntariat" in cats:
            return "Sprijin cu Impact"
        if data.energy_level == "high" or bool(cats & {"sport_natura", "miscare"}):
            return "Explorator Activ"
        if "creare" in cats:
            return "Creator în Flow"
        if data.social_preference == "community" or "comunitate" in cats:
            return "Conector Comunitar"
        return "Strateg Zen"

    def _profile_to_out(self, row: dict) -> UserProfileOut:
        archetype = row["dopamine_archetype"]
        desc, tip = ARCHETYPE_META.get(archetype, ARCHETYPE_META["Strateg Zen"])
        return UserProfileOut(
            **row,
            archetype_description=desc,
            daily_reset_tip=tip,
        )

    def save_profile(self, user_id: int, data: UserProfileIn) -> UserProfileOut:
        archetype = self._compute_archetype(data)
        saved = self.repo.upsert_profile(user_id, data, archetype)
        return self._profile_to_out(saved)

    def get_profile(self, user_id: int) -> UserProfileOut:
        row = self.repo.get_profile(user_id)
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Nu ai completat încă profilul psihologic",
            )
        return self._profile_to_out(row)

    def _score_event(self, event: dict, profile: dict, distance_km: Optional[float]) -> tuple[int, list[str]]:
        score = 0
        reasons: list[str] = []

        if event["category"] in profile["preferred_categories"]:
            score += 40
            reasons.append(f"Potrivit pentru interesul tău: {event['category']}")

        energy_diff = abs(ENERGY_ORDER[event["energy_level"]] - ENERGY_ORDER[profile["energy_level"]])
        if energy_diff == 0:
            score += 25
            reasons.append("Potrivire exactă cu nivelul tău de energie")
        elif energy_diff == 1:
            score += 12

        social_diff = abs(SOCIAL_ORDER[event["social_type"]] - SOCIAL_ORDER[profile["social_preference"]])
        if social_diff == 0:
            score += 25
            reasons.append("Format social potrivit preferinței tale")
        elif social_diff == 1:
            score += 12

        bonus_cats = STRESS_CATEGORY_BONUS.get(profile["stress_trigger"], set())
        if event["category"] in bonus_cats:
            score += 10
            reasons.append("Recomandat pentru reducerea factorului tău de stres")

        if distance_km is not None and distance_km <= 3.0:
            reasons.append(f"Foarte aproape de tine ({distance_km} km)")

        return min(score, 100), reasons

    def list_events(
        self,
        lat: Optional[float] = None,
        lng: Optional[float] = None,
        radius_km: Optional[float] = None,
        category: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> list[EventOut]:
        # Curăță automat orice eveniment a cărui dată a trecut
        self.repo.delete_expired_events()

        events = self.repo.get_active_events(category=category)
        profile = self.repo.get_profile(user_id) if user_id is not None else None

        results: list[EventOut] = []
        for ev in events:
            dist: Optional[float] = None
            if lat is not None and lng is not None:
                dist = self._haversine_km(lat, lng, ev["latitude"], ev["longitude"])
                if radius_km is not None and dist > radius_km:
                    continue

            match_score: Optional[int] = None
            reasons: list[str] = []
            if profile:
                match_score, reasons = self._score_event(ev, profile, dist)

            results.append(
                EventOut(
                    **ev,
                    distance_km=dist,
                    match_score=match_score,
                    match_reasons=reasons,
                )
            )

        if profile:
            results.sort(
                key=lambda item: (
                    -(item.match_score or 0),
                    item.distance_km if item.distance_km is not None else 9999.0,
                )
            )
        elif lat is not None and lng is not None:
            results.sort(key=lambda item: item.distance_km if item.distance_km is not None else 9999.0)

        return results