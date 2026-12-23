from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_admin
from app.enums import StatutCommande
from app.models import Categorie, Commande, LigneCommande, Produit, Utilisateur
from app.schemas.produit import (
    ProduitCreate,
    ProduitOut,
    ProduitPage,
    ProduitUpdate,
)

router = APIRouter(prefix="/produits", tags=["Produits"])


def _to_produit_out(p: Produit, cats: dict[int, str]) -> ProduitOut:
    return ProduitOut(
        id=p.id,
        reference=p.reference,
        designation=p.designation,
        categorie_id=p.categorie_id,
        categorie_nom=cats.get(p.categorie_id),
        prix_vente=p.prix_vente,
        quantite_stock=p.quantite_stock,
        seuil_min=p.seuil_min,
        en_alerte=p.quantite_stock <= p.seuil_min,
    )


def _cat_map(db: Session, produit_ids_cat: set[int]) -> dict[int, str]:
    if not produit_ids_cat:
        return {}
    return {c.id: c.nom for c in db.query(Categorie).filter(Categorie.id.in_(produit_ids_cat)).all()}


@router.get("", response_model=ProduitPage)
def list_produits(
    q: str | None = Query(default=None, description="Recherche reference ou designation"),
    categorie_id: int | None = Query(default=None),
    en_alerte: bool | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    query = db.query(Produit).filter_by(supprime=False)
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(Produit.reference.ilike(pattern), Produit.designation.ilike(pattern))
        )
    if categorie_id is not None:
        query = query.filter(Produit.categorie_id == categorie_id)
    if en_alerte is True:
        query = query.filter(Produit.quantite_stock <= Produit.seuil_min)

    total = query.count()
    items = (
        query.order_by(Produit.id)
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    cats = _cat_map(db, {p.categorie_id for p in items})
    pages = (total + limit - 1) // limit if limit else 0
    return ProduitPage(
        items=[_to_produit_out(p, cats) for p in items],
        total=total,
        page=page,
        limit=limit,
        pages=pages,
    )


@router.get("/{produit_id}", response_model=ProduitOut)
def get_produit(
    produit_id: int,
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    p = db.query(Produit).filter_by(id=produit_id, supprime=False).first()
    if p is None:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    cats = _cat_map(db, {p.categorie_id})
    return _to_produit_out(p, cats)


@router.post("", response_model=ProduitOut, status_code=201)
def create_produit(
    data: ProduitCreate,
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    if db.query(Produit).filter_by(reference=data.reference).first() is not None:
        raise HTTPException(status_code=409, detail="Reference deja utilisee")
    cat = db.query(Categorie).filter_by(id=data.categorie_id, supprime=False).first()
    if cat is None:
        raise HTTPException(status_code=404, detail="Categorie introuvable")
    p = Produit(
        reference=data.reference,
        designation=data.designation,
        categorie_id=data.categorie_id,
        prix_vente=data.prix_vente,
        quantite_stock=0,
        seuil_min=data.seuil_min,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return _to_produit_out(p, {cat.id: cat.nom})


@router.put("/{produit_id}", response_model=ProduitOut)
def update_produit(
    produit_id: int,
    data: ProduitUpdate,
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    p = db.query(Produit).filter_by(id=produit_id, supprime=False).first()
    if p is None:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    if data.categorie_id is not None and data.categorie_id != p.categorie_id:
        cat = db.query(Categorie).filter_by(id=data.categorie_id, supprime=False).first()
        if cat is None:
            raise HTTPException(status_code=404, detail="Categorie introuvable")
        p.categorie_id = data.categorie_id
    if data.designation is not None:
        p.designation = data.designation
    if data.prix_vente is not None:
        p.prix_vente = data.prix_vente
    if data.seuil_min is not None:
        p.seuil_min = data.seuil_min
    db.commit()
    db.refresh(p)
    cats = _cat_map(db, {p.categorie_id})
    return _to_produit_out(p, cats)


@router.delete("/{produit_id}", status_code=204)
def delete_produit(
    produit_id: int,
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    p = db.query(Produit).filter_by(id=produit_id, supprime=False).first()
    if p is None:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    pending = (
        db.query(LigneCommande)
        .join(Commande, Commande.id == LigneCommande.commande_id)
        .filter(
            LigneCommande.produit_id == produit_id,
            Commande.statut == StatutCommande.EN_ATTENTE,
        )
        .count()
    )
    if pending > 0:
        raise HTTPException(
            status_code=409,
            detail=f"Impossible de supprimer : {pending} commande(s) en attente contiennent ce produit",
        )
    p.supprime = True
    p.supprime_le = datetime.now(timezone.utc)
    db.commit()
