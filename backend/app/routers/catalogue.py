from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.enums import RoleUtilisateur
from app.models import Categorie, Produit, Utilisateur
from app.schemas.produit import CataloguePage, ProduitCatalogueOut

router = APIRouter(prefix="/catalogue", tags=["Catalogue"])


def _to_catalogue_out(p: Produit, cats: dict[int, str], is_admin: bool) -> ProduitCatalogueOut:
    return ProduitCatalogueOut(
        id=p.id,
        reference=p.reference,
        designation=p.designation,
        categorie_id=p.categorie_id,
        categorie_nom=cats.get(p.categorie_id),
        prix_vente=p.prix_vente,
        disponible=p.quantite_stock > 0,
        quantite_stock=p.quantite_stock if is_admin else None,
        en_alerte=(p.quantite_stock <= p.seuil_min) if is_admin else None,
    )


@router.get("", response_model=CataloguePage)
def catalogue(
    q: str | None = Query(default=None, description="Recherche reference ou designation"),
    categorie_id: int | None = Query(default=None),
    disponible: bool | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Produit).filter_by(supprime=False)
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(Produit.reference.ilike(pattern), Produit.designation.ilike(pattern))
        )
    if categorie_id is not None:
        query = query.filter(Produit.categorie_id == categorie_id)
    if disponible is True:
        query = query.filter(Produit.quantite_stock > 0)
    elif disponible is False:
        query = query.filter(Produit.quantite_stock <= 0)

    total = query.count()
    items = (
        query.order_by(Produit.designation)
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    cat_ids = {p.categorie_id for p in items}
    cats = (
        {c.id: c.nom for c in db.query(Categorie).filter(Categorie.id.in_(cat_ids)).all()}
        if cat_ids
        else {}
    )
    is_admin = user.role == RoleUtilisateur.ADMIN
    pages = (total + limit - 1) // limit if limit else 0
    return CataloguePage(
        items=[_to_catalogue_out(p, cats, is_admin) for p in items],
        total=total,
        page=page,
        limit=limit,
        pages=pages,
    )


@router.get("/{produit_id}", response_model=ProduitCatalogueOut)
def catalogue_detail(
    produit_id: int,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    p = db.query(Produit).filter_by(id=produit_id, supprime=False).first()
    if p is None:
        raise HTTPException(status_code=404, detail="Produit introuvable")
    cat = db.query(Categorie).filter_by(id=p.categorie_id).first()
    cats = {cat.id: cat.nom} if cat else {}
    is_admin = user.role == RoleUtilisateur.ADMIN
    return _to_catalogue_out(p, cats, is_admin)
