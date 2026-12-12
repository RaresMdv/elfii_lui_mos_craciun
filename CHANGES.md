# Modificări

## Evenimente (complet)

Administratorii (Moș Crăciun / `superadmin`) și moderatorii pot crea, edita și șterge evenimente.
Oricine (chiar și fără cont) vede evenimentele **actuale** (în desfășurare + viitoare) și pe cele **trecute**.

### Cum se decide dacă un eveniment e actual sau trecut
Statusul se calculează în baza de date față de `NOW()`, deci nu depinde de ceasul browserului:

| Status | Condiție |
|---|---|
| `upcoming` – Urmează | `data` > acum |
| `ongoing` – În desfășurare | `data` ≤ acum ≤ `data_sfarsit` |
| `past` – Încheiat | `data_sfarsit` (sau `data`, dacă nu are sfârșit) < acum |

### API
| Metodă | Rută | Cine | Detalii |
|---|---|---|---|
| GET | `/events?period=present\|past\|all&limit=&offset=` | public | răspuns `{ items, total }`; `present` = cele mai apropiate primele, `past` = cele mai recente primele |
| GET | `/events/{id}` | public | |
| POST | `/events` | superadmin, moderator | `title`, `descriere`, `locatie`, `data`, opțional `data_sfarsit`, `image_url` |
| PUT | `/events/{id}` | superadmin, moderator | actualizare parțială; `data_sfarsit` / `image_url` pot fi trimise `null` ca să fie șterse |
| DELETE | `/events/{id}` | superadmin, moderator | |

Validări: data de sfârșit nu poate fi înaintea celei de început (422).

### Bază de date
`core/migrations.py` rulează la pornire și e idempotentă: creează tabela `events` sau o aduce la zi
(`data_sfarsit`, `image_url`, `created_at`, index pe `data`). Dacă tabela a fost creată de o versiune mai veche
(ex. coloane `description` / `location_name` / `event_date`), valorile sunt copiate în coloanele noi și
constrângerile NOT NULL ale coloanelor nefolosite sunt relaxate. Nu se șterge nimic.

### Frontend
- `/events` – tab-uri **Actuale** / **Trecute** (cu număr de evenimente), badge de status, „Arată mai multe”;
  pentru admin/moderator: „+ Eveniment nou”, Editează, Șterge.
- `/events/:id` – pagină de detaliu (imagine, interval, locație, descriere) + editare/ștergere pentru admin.
- Prima pagină – „Evenimente apropiate” (primele 3 actuale), cu link către detaliu.
- Fișiere: `pages/Events.jsx`, `pages/EventDetail.jsx` [nou], `components/EventForm.jsx` [nou],
  `api/client.js`, `utils/format.js`, `App.jsx`, `pages/Home.jsx`, `styles/index.css`.

## Curățenie în repo
- Șters `backend/backend/` – copie veche și duplicată a backend-ului (codul activ e în `backend/`).
- Șters submodulul rupt `elfii_lui_mos_craciun` (repo-ul se referea la el însuși, fără `.gitmodules`).
- `requirements.txt`: adăugat `python-multipart` (necesar pentru uploadul OCR – fără el serverul nu pornea);
  `uvloop` se instalează doar pe Linux/macOS (nu există pe Windows).
- `main.py`: eliminat importul duplicat al routerelor.

## Pornire
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload        # http://localhost:8000/docs

cd frontend
npm install
npm run dev                      # http://localhost:5173
```

## Istoric anterior
- `POST /letters/{id}/cancel` – elful renunță la scrisoarea rezervată.
- `PATCH /receptioner/orders/{id}` `{"action":"extend"}` – prelungire +24h.
- Upload scrisori prin OCR, rol `moderator`, necesități și donații.
