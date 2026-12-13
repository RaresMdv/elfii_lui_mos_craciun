# Whiswell — Fântâna dorințelor

**Whiswell** (în perioada sărbătorilor: *Elfii lui Moș Crăciun*) este o platformă web prin care voluntarii împlinesc dorințele copiilor care scriu scrisori către Moș Crăciun.

## Ideea

Scrisorile copiilor ajung la organizație, sunt încărcate în platformă (poza scrisorii este citită automat cu AI, inclusiv scrisul de mână), iar voluntarii („elfii”) aleg o scrisoare și își asumă cadoul. Scrisoarea este rezervată 3 zile, fiecare voluntar poate avea cel mult 3 scrisori active, iar la livrare un recepționer confirmă predarea. Pe lângă scrisori, platforma publică evenimentele organizației și o listă de obiecte necesare pentru donații.

### Ce poate face fiecare rol

| Rol | Ce poate face |
|---|---|
| **Vizitator** | vede scrisorile, evenimentele și necesitățile; poate crea cont |
| **Voluntar / Elf** | rezervă scrisori (max. 3 simultan, 3 zile), vede timpul rămas, își anulează rezervarea, donează pentru necesități |
| **Recepționist** | caută o scrisoare după ID, o marchează ca livrată, extinde rezervarea cu 24h sau o anulează |
| **Administrator (Moș Crăciun)** | adaugă / modifică / șterge scrisori (cu poză și OCR), evenimente și necesități; schimbă rolul utilizatorilor |

### Funcționalități principale

- Încărcarea unei poze cu scrisoarea completează automat formularul (nume copil, text) prin OCR cu AI
- Listă paginată de scrisori, cu carduri care se extind și rezervare dintr-un click
- Evenimente cu numărătoare inversă și fișier de calendar (.ics)
- Necesități și donații, cu progres vizibil
- Conturi cu autentificare securizată (JWT) și roluri
- Temă normală (Whiswell) și temă de Crăciun, comutabile dintr-un buton rotund cu brad; design responsiv, footer cu date de contact și social media

## Tehnologii folosite

| Zonă | Tehnologii |
|---|---|
| **Limbaje** | Python 3.13, JavaScript (ES2022), HTML5, CSS3, SQL |
| **Frontend** | React 18, React Router 6, Vite 5, CSS vanilla |
| **Backend** | FastAPI, Uvicorn, Pydantic |
| **Bază de date** | PostgreSQL (driver `psycopg2`) |
| **Autentificare** | JWT (PyJWT), parole criptate cu bcrypt |
| **AI / OCR** | Google Gemini API (citirea scrisului de mână din poze); OCR.space API ca alternativă pentru text tipărit |
| **Altele** | python-dotenv (configurare), Pillow (opțional, pregătirea imaginilor), StaticFiles (servirea pozelor încărcate) |

## Rulare locală

### 1. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install fastapi uvicorn psycopg2-binary pydantic bcrypt pyjwt python-dotenv python-multipart email-validator pillow certifi
uvicorn main:app --reload --port 8000
```

Creează un fișier `.env` (în rădăcina proiectului sau în `backend/`):

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=elfii_mos_craciun
DB_USER=postgres
DB_PASSWORD=parola_ta
JWT_SECRET=un-secret-lung-si-aleatoriu
GEMINI_API_KEY=cheia_ta_din_Google_AI_Studio
```

Contul de administrator inițial: `admin` / `admin123` (schimbă parola după prima conectare).

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env            # VITE_API_URL=http://localhost:8000
npm run dev
```

Aplicația rulează la `http://localhost:5173`, API-ul la `http://localhost:8000` (documentație interactivă la `/docs`).

## Structura proiectului

```
backend/
  main.py               pornirea aplicației FastAPI
  routers/              endpoint-urile (auth, scrisori, evenimente, necesități, recepție, admin)
  services/             logica de business (inclusiv ocr_service.py)
  repositories/         interogările SQL
  domain/               modele Pydantic și enum-uri (roluri, statusuri)
  core/                 configurare, conexiune DB, securitate, migrări
frontend/
  src/pages/            Home, Events, Login, Register, Profile, Crud (administrare), FindLetter
  src/components/       Header, Footer, LetterCard, Modal, ThemeToggle ș.a.
  src/context/          autentificare, teme, notificări
  src/api/client.js     toate apelurile către backend
  src/styles/           stilurile și temele
```

## Echipa

Negoita Mircea-Manuel
Moldovan Rares
Nemes Ioana
Peteleu Denis-Andrei
