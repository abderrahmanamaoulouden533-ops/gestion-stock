from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.config import settings
from app.database import engine
from app.routers import (
    auth as auth_router,
    catalogue as catalogue_router,
    categories as categories_router,
    chat as chat_router,
    commandes as commandes_router,
    demandes_appro as demandes_appro_router,
    fournisseur_produits as fournisseur_produits_router,
    mouvements as mouvements_router,
    produits as produits_router,
    utilisateurs as utilisateurs_router,
)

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

app.include_router(auth_router.router)
app.include_router(utilisateurs_router.router)
app.include_router(categories_router.router)
app.include_router(produits_router.router)
app.include_router(catalogue_router.router)
app.include_router(mouvements_router.router)
app.include_router(commandes_router.router)
app.include_router(demandes_appro_router.router)
app.include_router(fournisseur_produits_router.router)
app.include_router(chat_router.router)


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
            tables = conn.execute(
                text(
                    "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public'"
                )
            ).scalar()
        return {
            "status": "healthy",
            "database": "connected",
            "select_1": result,
            "table_count": tables,
        }
    except Exception as e:
        return {"status": "error", "detail": str(e)}