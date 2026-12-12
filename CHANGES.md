# Modificări – cancel letter, evenimente, extend 24h

Copiază folderele `backend/` și `frontend/` peste repo (păstrează căile). Dacă ai modificat între timp
fișierele marcate [M], compară-le înainte (`git diff`) în loc să le suprascrii orbește.

## Backend
- [N] `domain/event.py`, `repositories/event_repository.py`, `services/event_service.py`, `routers/event_router.py`
- [N] `core/migrations.py` – creează automat tabela `events` la pornire (nu trebuie SQL manual)
- [M] `main.py` – `ensure_schema()` în lifespan + `include_router(event_router)`
- [M] `repositories/letter_repository.py` – `cancel_claim_by_user`, `extend_claim`
- [M] `services/letter_service.py` – `cancel_letter`
- [M] `routers/letter_router.py` – `POST /letters/{id}/cancel`
- [M] `services/reception_service.py` – acțiunea `extend` (+24h)

## API nou
| Metodă | Rută | Cine |
|---|---|---|
| POST | `/letters/{id}/cancel` | elful care deține scrisoarea |
| GET | `/events?upcoming_only=&limit=` , `/events/{id}` | public |
| POST / PUT / DELETE | `/events`, `/events/{id}` | superadmin |
| PATCH | `/receptioner/orders/{id}` `{"action":"extend"}` | receptioner |

## Frontend
- [N] `src/pages/Events.jsx` (`/events`, public; admin: creare/editare/ștergere)
- [M] `api/client.js`, `utils/format.js`, `App.jsx`, `components/Header.jsx`, `pages/Home.jsx` (evenimente apropiate), `pages/Profile.jsx` (buton „Renunță la scrisoare”), `styles/index.css`
