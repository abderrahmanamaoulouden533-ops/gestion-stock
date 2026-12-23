from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models import Categorie, Produit, Utilisateur
from app.schemas.categorie import CategorieCreate, CategorieOut, CategorieUpdate

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=list[CategorieOut])
def list_categories(
    db: Session = Depends(get_db),
    _user: Utilisateur = Depends(get_current_user),
):
    return (
        db.query(Categorie)
        .filter_by(supprime=False)
        .order_by(Categorie.nom)
        .all()
    )


@router.post("", response_model=CategorieOut, status_code=201)
def create_categorie(
    data: CategorieCreate,
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    if db.query(Categorie).filter_by(nom=data.nom).first() is not None:
        raise HTTPException(status_code=409, detail="Nom de categorie deja utilise")
    cat = Categorie(nom=data.nom)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.put("/{cat_id}", response_model=CategorieOut)
def update_categorie(
    cat_id: int,
    data: CategorieUpdate,
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    cat = db.query(Categorie).filter_by(id=cat_id, supprime=False).first()
    if cat is None:
        raise HTTPException(status_code=404, detail="Categorie introuvable")
    if data.nom != cat.nom:
        if db.query(Categorie).filter_by(nom=data.nom).first() is not None:
            raise HTTPException(status_code=409, detail="Nom de categorie deja utilise")
    cat.nom = data.nom
    db.commit()
    db.refresh(cat)
    return cat


@router.delete("/{cat_id}", status_code=204)
def delete_categorie(
    cat_id: int,
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    cat = db.query(Categorie).filter_by(id=cat_id, supprime=False).first()
    if cat is None:
        raise HTTPException(status_code=404, detail="Categorie introuvable")
    active = db.query(Produit).filter_by(categorie_id=cat_id, supprime=False).count()
    if active > 0:
        raise HTTPException(
            status_code=409,
            detail=f"Impossible de supprimer : {active} produit(s) actif(s) dans cette categorie",
        )
    cat.supprime = True
    cat.supprime_le = datetime.now(timezone.utc)
    db.commit()
