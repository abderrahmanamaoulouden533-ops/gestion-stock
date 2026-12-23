from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.enums import RoleUtilisateur, StatutDemandeAppro
from app.models import DemandeAppro, LigneAppro, Produit, Utilisateur
from app.schemas.demande_appro import (
    DemandeApproCreate,
    DemandeApproOut,
    DemandeApproPage,
    DemandeApproRepondreIn,
    LigneApproOut,
)
from app.services import appro_service

router = APIRouter(prefix="/demandes-appro", tags=["Approvisionnement"])


def _to_out(db: Session, dem: DemandeAppro) -> DemandeApproOut:
    fourn = db.query(Utilisateur).filter_by(id=dem.fournisseur_id).first()
    lignes = db.query(LigneAppro).filter_by(demande_id=dem.id).all()
    pids = {l.produit_id for l in lignes}
    produits = (
        {p.id: p for p in db.query(Produit).filter(Produit.id.in_(pids)).all()}
        if pids
        else {}
    )
    lignes_out = [
        LigneApproOut(
            id=l.id,
            produit_id=l.produit_id,
            produit_reference=produits[l.produit_id].reference if l.produit_id in produits else None,
            produit_designation=produits[l.produit_id].designation if l.produit_id in produits else None,
            quantite=l.quantite,
        )
        for l in lignes
    ]
    return DemandeApproOut(
        id=dem.id,
        numero=dem.numero,
        fournisseur_id=dem.fournisseur_id,
        fournisseur_nom=fourn.nom if fourn else None,
        statut=dem.statut,
        delai_propose=dem.delai_propose,
        prix_propose=dem.prix_propose,
        motif_refus=dem.motif_refus,
        cree_le=dem.cree_le,
        lignes=lignes_out,
    )


@router.get("", response_model=DemandeApproPage)
def list_demandes(
    statut: StatutDemandeAppro | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(DemandeAppro)
    if user.role == RoleUtilisateur.FOURNISSEUR:
        query = query.filter(DemandeAppro.fournisseur_id == user.id)
    elif user.role == RoleUtilisateur.ADMIN:
        pass
    else:
        raise HTTPException(status_code=403, detail="Acces refuse")
    if statut is not None:
        query = query.filter(DemandeAppro.statut == statut)
    total = query.count()
    items = (
        query.order_by(DemandeAppro.cree_le.desc(), DemandeAppro.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    pages = (total + limit - 1) // limit if limit else 0
    return DemandeApproPage(
        items=[_to_out(db, d) for d in items],
        total=total,
        page=page,
        limit=limit,
        pages=pages,
    )


@router.get("/{demande_id}", response_model=DemandeApproOut)
def get_demande(
    demande_id: int,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    dem = db.query(DemandeAppro).filter_by(id=demande_id).first()
    if dem is None:
        raise HTTPException(status_code=404, detail="Demande introuvable")
    if user.role == RoleUtilisateur.FOURNISSEUR and dem.fournisseur_id != user.id:
        raise HTTPException(status_code=403, detail="Cette demande ne vous concerne pas")
    if user.role == RoleUtilisateur.CLIENT:
        raise HTTPException(status_code=403, detail="Acces refuse")
    return _to_out(db, dem)


@router.post("", response_model=DemandeApproOut, status_code=201)
def post_demande(
    data: DemandeApproCreate,
    admin: Utilisateur = Depends(require_admin),
    db: Session = Depends(get_db),
):
    dem = appro_service.creer_demande(db, data, admin)
    return _to_out(db, dem)


@router.post("/{demande_id}/repondre", response_model=DemandeApproOut)
def repondre(
    demande_id: int,
    data: DemandeApproRepondreIn,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role != RoleUtilisateur.FOURNISSEUR:
        raise HTTPException(status_code=403, detail="Reserve aux fournisseurs")
    dem = appro_service.repondre_demande(db, demande_id, data, user)
    return _to_out(db, dem)


@router.post("/{demande_id}/expedier", response_model=DemandeApproOut)
def expedier(
    demande_id: int,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role != RoleUtilisateur.FOURNISSEUR:
        raise HTTPException(status_code=403, detail="Reserve aux fournisseurs")
    dem = appro_service.expedier_demande(db, demande_id, user)
    return _to_out(db, dem)


@router.post("/{demande_id}/recevoir", response_model=DemandeApproOut)
def recevoir(
    demande_id: int,
    admin: Utilisateur = Depends(require_admin),
    db: Session = Depends(get_db),
):
    dem = appro_service.recevoir_demande(db, demande_id, admin)
    return _to_out(db, dem)
