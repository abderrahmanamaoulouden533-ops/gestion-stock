from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Utilisateur
from app.schemas.chat import ChatIn, ChatOut
from app.services.chat_service import repondre_chat

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatOut)
def chat(
    body: ChatIn,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    try:
        return repondre_chat(db, user, body.message)
    except Exception as e:
        return {
            "reponse": f"Une erreur interne est survenue : {type(e).__name__}",
            "outils_utilises": [],
            "mode": "fallback",
        }