# Frontend – Elfii lui Moș Crăciun

React 18 + Vite + react-router-dom, CSS vanilla. Fără alte librării.

## Rulare
```bash
cd frontend
npm install
cp .env.example .env     # VITE_API_URL=http://localhost:8000
npm run dev              # http://localhost:5173
```
Backend (din `backend/`): `uvicorn main:app --reload --port 8000`
CORS e deja `*` în `main.py`. Cont seed: `admin` / `admin123` (Moș Crăciun).

## Rute
| Rută | Cine | Ce face |
|---|---|---|
| `/` | toți | listă paginată (9/pagină), card care se extinde cu slide; buton „Vreau să fac eu cadoul” doar pentru elfi (vizitatorii primesc mesaj de conectare) |
| `/login`, `/register` | vizitatori | formulare auth (username unic, email, telefon, parolă) |
| `/profile/:profileId` | logat | date cont, schimbare parolă, deconectare; elfii văd scrisorile rezervate + countdown + data exactă a expirării |
| `/crud` | superadmin | 4 acțiuni în modal + tabel cu toate scrisorile |
| `/find-letter` | receptioner | căutare după ID, detalii scrisoare + elf, „livrată” / „extinde 24h” / „anulează” |

## Structură
```
src/
  api/client.js        toate apelurile către backend (un singur loc)
  context/             AuthContext (JWT în localStorage), ToastContext
  components/          Header, LetterCard, Pagination, Countdown, Modal, ProtectedRoute, Spinner
  pages/               Home, Login, Register, Profile, Crud, FindLetter
  utils/format.js      date, etichete, countdown
  styles/index.css     toate stilurile
```

## Ce lipsește din backend (frontend-ul e deja pregătit)
1. **Extinde cu 24h** – `/find-letter` trimite `PATCH /receptioner/orders/{id}` cu `{"action":"extend"}`. Adaugă:
```python
# letter_repository.py
def extend_claim(self, letter_id: int) -> bool:
    with get_db_cursor() as cur:
        cur.execute(
            "UPDATE letters SET claimed_at = claimed_at + INTERVAL '24 hours' "
            "WHERE id = %s AND status = 'claimed'", (letter_id,))
        return cur.rowcount > 0

# reception_service.py, în process_order:
elif action == "extend":
    ok = self.repo.extend_claim(letter_id)
```
2. **Telefon** – formularul de register îl trimite ca `telefon`, dar `UserCreate` nu îl are (Pydantic îl ignoră). Trebuie coloană + câmp în `UserCreate`.
3. **Validare email** – nu există încă (nici endpoint de confirmare).
4. **Fus orar** – dacă `claimed_at` e `TIMESTAMP` (fără tz), frontend-ul îl tratează ca UTC. Dacă countdown-ul e decalat cu ore, schimbă coloana în `TIMESTAMPTZ`.
5. `GET /letters` întoarce doar scrisorile `unclaimed`, deci un elf nu poate vedea pe `/` scrisorile deja luate (cum e și în spec).
