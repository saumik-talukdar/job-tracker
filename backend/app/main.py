from fastapi import FastAPI

from app.routers import health, auth, users, application

app = FastAPI(title="Job Tracker API", version="0.1.0")

app.include_router(health.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(application.router, prefix="/api/v1")