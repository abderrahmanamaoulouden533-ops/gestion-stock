from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings


app = FastAPI(
    title="Gestion de Stock API",
    description="API de gestion de stock - Mohamed Hajjaj (EMSI 2026-2027)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "application": "Gestion de Stock",
        "version": "1.0.0",
        "status": "ok",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timezone": settings.app_timezone,
        "currency": settings.app_currency,
        "locale": settings.app_locale,
    }
