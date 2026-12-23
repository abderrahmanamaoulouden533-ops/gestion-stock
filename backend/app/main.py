from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.config import settings
from app.database import engine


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


@app.get("/health/db")
def health_db():
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1")).scalar()
            tables = conn.execute(text(
                "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public'"
            )).scalar()
        return {
            "status": "healthy",
            "database": "connected",
            "select_1": result,
            "table_count": tables,
        }
    except Exception as e:
        return {"status": "error", "detail": str(e)}
