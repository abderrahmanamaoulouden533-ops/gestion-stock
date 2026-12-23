from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Utilisateur
from app.schemas.auth import LoginIn, RefreshIn, RegisterClientIn, TokenOut
from app.schemas.utilisateur import (
    MeChangePasswordIn,
    MeUpdateIn,
    UtilisateurOut,
)
from app.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.services.auth_service import authenticate_user, register_client

router = APIRouter(prefix="/auth", tags=["Auth"])


def _build_token_out(user: Utilisateur) -> TokenOut:
    return TokenOut(
        access_token=create_access_token(user.email, user.role.value),
        refresh_token=create_refresh_token(user.email, user.role.value),
        role=user.role.value,
        nom=user.nom,
    )


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = authenticate_user(db, data)
    return _build_token_out(user)


@router.post("/register", response_model=TokenOut, status_code=201)
def register(data: RegisterClientIn, db: Session = Depends(get_db)):
    user = register_client(db, data)
    return _build_token_out(user)


@router.post("/refresh", response_model=TokenOut)
def refresh(data: RefreshIn, db: Session = Depends(get_db)):
    payload = decode_token(data.refresh_token)
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Refresh token invalide ou expire")
    user = db.query(Utilisateur).filter_by(email=payload.get("sub"), supprime=False).first()
    if user is None or not user.actif:
        raise HTTPException(status_code=401, detail="Utilisateur introuvable ou desactive")
    return _build_token_out(user)


@router.get("/me", response_model=UtilisateurOut)
def me(user: Utilisateur = Depends(get_current_user)):
    return user


@router.put("/me", response_model=UtilisateurOut)
def update_me(
    data: MeUpdateIn,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if data.nom is not None:
        user.nom = data.nom
    if data.telephone is not None:
        user.telephone = data.telephone
    if data.adresse is not None:
        user.adresse = data.adresse
    db.commit()
    db.refresh(user)
    return user


@router.put("/me/password", status_code=204)
def change_password(
    data: MeChangePasswordIn,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(data.ancien_mot_de_passe, user.mot_de_passe_hash):
        raise HTTPException(status_code=400, detail="Ancien mot de passe incorrect")
    user.mot_de_passe_hash = hash_password(data.nouveau_mot_de_passe)
    db.commit()
