from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.routes import router


app = FastAPI(
    title=settings.app_name,
    description="Prerequisite-aware Retrieval for Individualized Student Mastery",
    version=settings.app_version,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4321"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "name": settings.app_name,
        "full_name": "Prerequisite-aware Retrieval for Individualized Student Mastery",
        "version": settings.app_version,
        "environment": settings.environment,
        "status": "running",
    }
