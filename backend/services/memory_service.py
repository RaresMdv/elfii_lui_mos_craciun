from collections import Counter
from fastapi import HTTPException, status
from domain.memory import MemoryOut, MemoryStatsOut, QRScanRequest
from repositories.memory_repository import MemoryRepository
from datetime import date

class MemoryService:
    def __init__(self, repo: MemoryRepository):
        self.repo = repo

    def scan_qr_and_save_memory(self, user_id: int, data: QRScanRequest) -> MemoryOut:
        clean_token = data.qr_token.strip()
        event = self.repo.get_event_by_qr_token(clean_token)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cod QR invalid sau evenimentul nu mai există",
            )

        existing = self.repo.get_memory_by_user_and_event(user_id, event["id"])
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ai scanat deja codul QR pentru acest eveniment — amintirea este deja salvată",
            )

        saved = self.repo.record_checkin_and_memory(
            user_id=user_id,
            event=event,
            personal_note=data.personal_note,
        )
        return MemoryOut(**saved)

    def get_my_memories(self, user_id: int) -> list[MemoryOut]:
        rows = self.repo.get_user_memories(user_id)
        return [MemoryOut(**row) for row in rows]

    def update_note(self, memory_id: int, user_id: int, personal_note: str) -> MemoryOut:
        updated = self.repo.update_memory_note(memory_id, user_id, personal_note)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Amintirea nu a fost găsită",
            )
        return MemoryOut(**updated)

    def get_my_stats(self, user_id: int) -> MemoryStatsOut:
        rows = self.repo.get_user_memories(user_id)
        counts = Counter(row["event_category"] for row in rows)
        total = len(rows)
        points = total * 100

        if total == 0:
            level = "La început de drum"
        elif total <= 2:
            level = "Explorator Offline"
        elif total <= 5:
            level = "Constructor de Obiceiuri"
        else:
            level = "Maestru al Dopaminei"

        dates = sorted({row["visited_at"].astimezone().date() for row in rows}, reverse=True)
        streak = 0
        if dates and (date.today() - dates[0]).days <= 1:
            streak = 1
            for i in range(1, len(dates)):
                if (dates[i - 1] - dates[i]).days == 1:
                    streak += 1
                else:
                    break

        return MemoryStatsOut(
            total_memories=total,
            dopamine_points=points,
            current_streak_days=streak,
            level_title=level,
            by_category=dict(counts),
        )