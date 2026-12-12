from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.migrations import ensure_schema
from core.seed import seed_superadmin
from routers import auth_router, admin_router, letter_router, reception_router, event_router
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from routers import auth_router, admin_router, letter_router, reception_router, event_router, need_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_schema()
    seed_superadmin()
    yield


app = FastAPI(title="Elfii Lui Moș Crăciun API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

uploads_dir = Path(__file__).resolve().parent / "uploads"
uploads_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")

app.include_router(need_router.router)

app.include_router(auth_router.router)
app.include_router(admin_router.router)
app.include_router(letter_router.router)
app.include_router(reception_router.router)
app.include_router(event_router.router)
