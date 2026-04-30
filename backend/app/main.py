from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.health import router as health_router
from app.api.routes.history import router as history_router
from app.api.routes.triage import router as triage_router
from app.core.database import ensure_database
from app.core.settings import get_settings


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_database()
    yield


settings = get_settings()

app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(triage_router, prefix="/api")
app.include_router(history_router, prefix="/api")
