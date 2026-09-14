from fastapi import FastAPI

from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    description="Prerequisite-aware Retrieval for Individualized Student Mastery",
    version=settings.app_version,
)


@app.get("/")
def root():
    return {
        "name": settings.app_name,
        "full_name": "Prerequisite-aware Retrieval for Individualized Student Mastery",
        "version": settings.app_version,
        "environment": settings.environment,
        "status": "running",
    }