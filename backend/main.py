from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.migrations import ensure_schema
from core.seed import seed_superadmin
from routers import (
    auth_router,
    admin_router,
    letter_router,
    reception_router,
    recommendation_router,
    event_router,
    memory_router,
)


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

app.include_router(auth_router.router)
app.include_router(admin_router.router)
app.include_router(letter_router.router)
app.include_router(reception_router.router)
app.include_router(recommendation_router.router)
app.include_router(event_router.router)
app.include_router(memory_router.router)