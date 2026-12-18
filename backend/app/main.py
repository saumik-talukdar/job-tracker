from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import application, auth, health, notes, stats, users

app = FastAPI(title="Job Tracker API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,  # auth uses the Authorization header, not cookies
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(application.router, prefix="/api/v1")
app.include_router(notes.router, prefix="/api/v1")
app.include_router(stats.router, prefix="/api/v1")
