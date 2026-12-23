from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_admin
from app.models import Utilisateur
from app.schemas.utilisateur import (
    UtilisateurCreate,
    UtilisateurOut,
    UtilisateurUpdate,
)
from app.security import hash_password

router = APIRouter(prefix="/utilisateurs", tags=["Utilisateurs"])


@router.get("", response_model=list[UtilisateurOut])
def list_users(
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    return db.query(Utilisateur).filter_by(supprime=False).order_by(Utilisateur.id).all()


@router.post("", response_model=UtilisateurOut, status_code=201)
def create_user(
    data: UtilisateurCreate,
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    if db.query(Utilisateur).filter_by(email=data.email).first() is not None:
        raise HTTPException(status_code=409, detail="Email deja utilise")
    user = Utilisateur(
        email=data.email,
        mot_de_passe_hash=hash_password(data.mot_de_passe),
        nom=data.nom,
        telephone=data.telephone,
        adresse=data.adresse,
        role=data.role,
        actif=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/{user_id}", response_model=UtilisateurOut)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    user = db.query(Utilisateur).filter_by(id=user_id, supprime=False).first()
    if user is None:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")
    return user


@router.put("/{user_id}", response_model=UtilisateurOut)
def update_user(
    user_id: int,
    data: UtilisateurUpdate,
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    user = db.query(Utilisateur).filter_by(id=user_id, supprime=False).first()
    if user is None:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")
    if data.nom is not None:
        user.nom = data.nom
    if data.telephone is not None:
        user.telephone = data.telephone
    if data.adresse is not None:
        user.adresse = data.adresse
    if data.actif is not None:
        user.actif = data.actif
    if data.role is not None:
        user.role = data.role
    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=204)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    user = db.query(Utilisateur).filter_by(id=user_id, supprime=False).first()
    if user is None:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")
    if user.email == "admin@stock.ma":
        raise HTTPException(status_code=400, detail="Impossible de supprimer l admin de demo")
    user.supprime = True
    user.supprime_le = datetime.now(timezone.utc)
    user.actif = False
    db.commit()
