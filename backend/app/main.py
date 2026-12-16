from fastapi import FastAPI

from app.routers import health

app = FastAPI(title="Job Tracker API", version="0.1.0")

app.include_router(health.router, prefix="/api/v1")