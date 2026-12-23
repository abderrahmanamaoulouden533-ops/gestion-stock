from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.enums import RoleUtilisateur
from app.models import Utilisateur
from app.schemas.auth import LoginIn, RegisterClientIn
from app.security import hash_password, verify_password


def authenticate_user(db: Session, data: LoginIn) -> Utilisateur:
    user = db.query(Utilisateur).filter_by(email=data.email, supprime=False).first()
    if user is None or not verify_password(data.mot_de_passe, user.mot_de_passe_hash):
        raise HTTPException(status_code=401, detail="Identifiants invalides")
    if not user.actif:
        raise HTTPException(status_code=403, detail="Compte desactive")
    return user


def register_client(db: Session, data: RegisterClientIn) -> Utilisateur:
    existing = db.query(Utilisateur).filter_by(email=data.email).first()
    if existing is not None:
        raise HTTPException(status_code=409, detail="Email deja utilise")
    user = Utilisateur(
        email=data.email,
        mot_de_passe_hash=hash_password(data.mot_de_passe),
        nom=data.nom,
        telephone=data.telephone,
        adresse=data.adresse,
        role=RoleUtilisateur.CLIENT,
        actif=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
