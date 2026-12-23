from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.enums import RoleUtilisateur, StatutDemandeAppro, TypeMouvement
from app.models import (
    DemandeAppro,
    LigneAppro,
    Mouvement,
    Produit,
    Utilisateur,
)
from app.schemas.demande_appro import DemandeApproCreate, DemandeApproRepondreIn


def _next_numero(db: Session) -> str:
    year = datetime.now(timezone.utc).year
    count = db.query(DemandeAppro).count()
    for i in range(count + 1, count + 1000):
        numero = f"APP-{year}-{i:05d}"
        if db.query(DemandeAppro).filter_by(numero=numero).first() is None:
            return numero
    raise HTTPException(status_code=500, detail="Impossible de generer un numero d appro")


def creer_demande(db: Session, data: DemandeApproCreate, admin: Utilisateur) -> DemandeAppro:
    fourn = db.query(Utilisateur).filter_by(id=data.fournisseur_id, supprime=False).first()
    if fourn is None or fourn.role != RoleUtilisateur.FOURNISSEUR:
        raise HTTPException(status_code=422, detail="Fournisseur introuvable ou invalide")
    if not fourn.actif:
        raise HTTPException(status_code=422, detail="Fournisseur desactive")

    lignes = []
    for l in data.lignes:
        p = db.query(Produit).filter_by(id=l.produit_id, supprime=False).first()
        if p is None:
            raise HTTPException(
                status_code=422,
                detail=f"Produit {l.produit_id} introuvable ou supprime",
            )
        lignes.append(LigneAppro(produit_id=p.id, quantite=l.quantite))

    dem = DemandeAppro(
        numero=_next_numero(db),
        fournisseur_id=fourn.id,
        statut=StatutDemandeAppro.ENVOYEE,
    )
    db.add(dem)
    db.flush()
    for l in lignes:
        l.demande_id = dem.id
        db.add(l)
    db.commit()
    db.refresh(dem)
    return dem


def repondre_demande(
    db: Session,
    demande_id: int,
    data: DemandeApproRepondreIn,
    fournisseur: Utilisateur,
) -> DemandeAppro:
    dem = db.query(DemandeAppro).filter_by(id=demande_id).first()
    if dem is None:
        raise HTTPException(status_code=404, detail="Demande introuvable")
    if dem.fournisseur_id != fournisseur.id:
        raise HTTPException(status_code=403, detail="Cette demande ne vous concerne pas")
    if dem.statut != StatutDemandeAppro.ENVOYEE:
        raise HTTPException(
            status_code=409,
            detail=f"Reponse impossible : statut actuel = {dem.statut.value}",
        )

    if data.decision == "ACCEPTEE":
        if data.prix_propose is None:
            raise HTTPException(
                status_code=422,
                detail="prix_propose obligatoire en cas d acceptation",
            )
        dem.statut = StatutDemandeAppro.ACCEPTEE
        dem.delai_propose = data.delai_propose
        dem.prix_propose = data.prix_propose
        dem.motif_refus = None
    else:
        if not data.motif_refus or not data.motif_refus.strip():
            raise HTTPException(
                status_code=422,
                detail="motif_refus obligatoire en cas de refus",
            )
        dem.statut = StatutDemandeAppro.REFUSEE
        dem.motif_refus = data.motif_refus
        dem.delai_propose = None
        dem.prix_propose = None
    db.commit()
    db.refresh(dem)
    return dem


def expedier_demande(db: Session, demande_id: int, fournisseur: Utilisateur) -> DemandeAppro:
    dem = db.query(DemandeAppro).filter_by(id=demande_id).first()
    if dem is None:
        raise HTTPException(status_code=404, detail="Demande introuvable")
    if dem.fournisseur_id != fournisseur.id:
        raise HTTPException(status_code=403, detail="Cette demande ne vous concerne pas")
    if dem.statut != StatutDemandeAppro.ACCEPTEE:
        raise HTTPException(
            status_code=409,
            detail=f"Expedition impossible : statut actuel = {dem.statut.value}",
        )
    dem.statut = StatutDemandeAppro.EXPEDIEE
    db.commit()
    db.refresh(dem)
    return dem


def recevoir_demande(db: Session, demande_id: int, admin: Utilisateur) -> DemandeAppro:
    dem = db.query(DemandeAppro).filter_by(id=demande_id).first()
    if dem is None:
        raise HTTPException(status_code=404, detail="Demande introuvable")
    if dem.statut != StatutDemandeAppro.EXPEDIEE:
        raise HTTPException(
            status_code=409,
            detail=f"Reception impossible : statut actuel = {dem.statut.value}",
        )

    lignes = db.query(LigneAppro).filter_by(demande_id=dem.id).all()
    produit_ids = sorted({l.produit_id for l in lignes})
    produits = {
        p.id: p
        for p in db.query(Produit)
        .filter(Produit.id.in_(produit_ids))
        .with_for_update()
        .all()
    }
    for l in lignes:
        p = produits.get(l.produit_id)
        if p is None or p.supprime:
            db.rollback()
            raise HTTPException(
                status_code=409,
                detail=f"Produit {l.produit_id} indisponible",
            )
    for l in lignes:
        p = produits[l.produit_id]
        db.add(Mouvement(
            produit_id=p.id,
            type=TypeMouvement.ENTREE,
            quantite=l.quantite,
            delta=l.quantite,
            motif=f"Reception appro {dem.numero}",
            reference_doc=dem.numero,
            cree_par=admin.id,
        ))
        p.quantite_stock += l.quantite
    dem.statut = StatutDemandeAppro.RECUE
    db.commit()
    db.refresh(dem)
    return dem
