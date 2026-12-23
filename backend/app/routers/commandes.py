from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.enums import RoleUtilisateur, StatutCommande
from app.models import Commande, LigneCommande, Produit, Utilisateur
from app.schemas.commande import (
    CommandeCreate,
    CommandeOut,
    CommandePage,
    LigneCommandeOut,
)
from app.services import commande_service

router = APIRouter(prefix="/commandes", tags=["Commandes"])


def _to_out(db: Session, cmd: Commande) -> CommandeOut:
    client = db.query(Utilisateur).filter_by(id=cmd.client_id).first()
    lignes = db.query(LigneCommande).filter_by(commande_id=cmd.id).all()
    pids = {l.produit_id for l in lignes}
    produits = (
        {p.id: p for p in db.query(Produit).filter(Produit.id.in_(pids)).all()}
        if pids
        else {}
    )
    lignes_out = []
    total = Decimal("0")
    for l in lignes:
        p = produits.get(l.produit_id)
        st = l.prix_unitaire * l.quantite
        total += st
        lignes_out.append(
            LigneCommandeOut(
                id=l.id,
                produit_id=l.produit_id,
                produit_reference=p.reference if p else None,
                produit_designation=p.designation if p else None,
                quantite=l.quantite,
                prix_unitaire=l.prix_unitaire,
                sous_total=st,
            )
        )
    return CommandeOut(
        id=cmd.id,
        numero=cmd.numero,
        client_id=cmd.client_id,
        client_nom=client.nom if client else None,
        statut=cmd.statut,
        cree_le=cmd.cree_le,
        validee_le=cmd.validee_le,
        lignes=lignes_out,
        total=total,
    )


@router.get("", response_model=CommandePage)
def list_commandes(
    statut: StatutCommande | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Commande)
    if user.role == RoleUtilisateur.CLIENT:
        query = query.filter(Commande.client_id == user.id)
    elif user.role == RoleUtilisateur.ADMIN:
        pass
    else:
        raise HTTPException(status_code=403, detail="Acces refuse")
    if statut is not None:
        query = query.filter(Commande.statut == statut)

    total = query.count()
    items = (
        query.order_by(Commande.cree_le.desc(), Commande.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    pages = (total + limit - 1) // limit if limit else 0
    return CommandePage(
        items=[_to_out(db, c) for c in items],
        total=total,
        page=page,
        limit=limit,
        pages=pages,
    )


@router.get("/{commande_id}", response_model=CommandeOut)
def get_commande(
    commande_id: int,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cmd = db.query(Commande).filter_by(id=commande_id).first()
    if cmd is None:
        raise HTTPException(status_code=404, detail="Commande introuvable")
    if user.role == RoleUtilisateur.CLIENT and cmd.client_id != user.id:
        raise HTTPException(status_code=403, detail="Cette commande ne vous appartient pas")
    if user.role == RoleUtilisateur.FOURNISSEUR:
        raise HTTPException(status_code=403, detail="Acces refuse")
    return _to_out(db, cmd)


@router.post("", response_model=CommandeOut, status_code=201)
def post_commande(
    data: CommandeCreate,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role != RoleUtilisateur.CLIENT:
        raise HTTPException(status_code=403, detail="Reserve aux clients")
    cmd = commande_service.creer_commande(db, data, user)
    return _to_out(db, cmd)


@router.post("/{commande_id}/annuler", response_model=CommandeOut)
def annuler(
    commande_id: int,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role != RoleUtilisateur.CLIENT:
        raise HTTPException(status_code=403, detail="Reserve aux clients")
    cmd = commande_service.annuler_commande(db, commande_id, user)
    return _to_out(db, cmd)


@router.post("/{commande_id}/valider", response_model=CommandeOut)
def valider(
    commande_id: int,
    admin: Utilisateur = Depends(require_admin),
    db: Session = Depends(get_db),
):
    cmd = commande_service.valider_commande(db, commande_id, admin)
    return _to_out(db, cmd)


@router.post("/{commande_id}/refuser", response_model=CommandeOut)
def refuser(
    commande_id: int,
    admin: Utilisateur = Depends(require_admin),
    db: Session = Depends(get_db),
):
    cmd = commande_service.refuser_commande(db, commande_id, admin)
    return _to_out(db, cmd)
