from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.enums import RoleUtilisateur
from app.models import FournisseurProduit, Produit, Utilisateur
from app.schemas.produit import ProduitCatalogueOut

router = APIRouter(prefix="/fournisseur/produits", tags=["Fournisseur - Produits"])


def _to_out(p: Produit) -> ProduitCatalogueOut:
    return ProduitCatalogueOut(
        id=p.id,
        reference=p.reference,
        designation=p.designation,
        categorie_id=p.categorie_id,
        categorie_nom=None,
        prix_vente=p.prix_vente,
        disponible=p.quantite_stock > 0,
        quantite_stock=None,
        en_alerte=None,
    )


@router.get("", response_model=list[ProduitCatalogueOut])
def list_my_produits(
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role != RoleUtilisateur.FOURNISSEUR:
        raise HTTPException(status_code=403, detail="Reserve aux fournisseurs")
    rows = (
        db.query(Produit)
        .join(FournisseurProduit, FournisseurProduit.produit_id == Produit.id)
        .filter(FournisseurProduit.fournisseur_id == user.id, Produit.supprime == False)
        .order_by(Produit.designation)
        .all()
    )
    return [_to_out(p) for p in rows]


@router.post("/{produit_id}", status_code=201)
def add_my_produit(
    produit_id: int,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role != RoleUtilisateur.FOURNISSEUR:
        raise HTTPException(status_code=403, detail="Reserve aux fournisseurs")
    p = db.query(Produit).filter_by(id=produit_id, supprime=False).first()
    if p is None:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    existing = (
        db.query(FournisseurProduit)
        .filter_by(fournisseur_id=user.id, produit_id=produit_id)
        .first()
    )
    if existing is not None:
        raise HTTPException(status_code=409, detail="Produit deja dans votre liste")
    db.add(FournisseurProduit(fournisseur_id=user.id, produit_id=produit_id))
    db.commit()
    return {"status": "added", "produit_id": produit_id}


@router.delete("/{produit_id}", status_code=204)
def remove_my_produit(
    produit_id: int,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role != RoleUtilisateur.FOURNISSEUR:
        raise HTTPException(status_code=403, detail="Reserve aux fournisseurs")
    existing = (
        db.query(FournisseurProduit)
        .filter_by(fournisseur_id=user.id, produit_id=produit_id)
        .first()
    )
    if existing is None:
        raise HTTPException(status_code=404, detail="Produit non present dans votre liste")
    db.delete(existing)
    db.commit()
