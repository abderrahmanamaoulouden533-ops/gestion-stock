from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.enums import RoleUtilisateur, StatutCommande, TypeMouvement
from app.models import (
    Commande,
    LigneCommande,
    Mouvement,
    Produit,
    Utilisateur,
)
from app.schemas.commande import CommandeCreate


def _next_numero(db: Session) -> str:
    year = datetime.now(timezone.utc).year
    count = db.query(Commande).count()
    for i in range(count + 1, count + 1000):
        numero = f"CMD-{year}-{i:05d}"
        if db.query(Commande).filter_by(numero=numero).first() is None:
            return numero
    raise HTTPException(status_code=500, detail="Impossible de generer un numero de commande")


def creer_commande(db: Session, data: CommandeCreate, client: Utilisateur) -> Commande:
    if not data.lignes:
        raise HTTPException(status_code=422, detail="La commande doit contenir au moins une ligne")

    lignes_out: list[LigneCommande] = []
    for ligne in data.lignes:
        p = db.query(Produit).filter_by(id=ligne.produit_id, supprime=False).first()
        if p is None:
            raise HTTPException(
                status_code=422,
                detail=f"Produit {ligne.produit_id} introuvable ou supprime",
            )
        lignes_out.append(
            LigneCommande(
                produit_id=p.id,
                quantite=ligne.quantite,
                prix_unitaire=p.prix_vente,
            )
        )

    cmd = Commande(
        numero=_next_numero(db),
        client_id=client.id,
        statut=StatutCommande.EN_ATTENTE,
    )
    db.add(cmd)
    db.flush()
    for l in lignes_out:
        l.commande_id = cmd.id
        db.add(l)
    # H-02 : aucun decrement de stock ici
    db.commit()
    db.refresh(cmd)
    return cmd


def annuler_commande(db: Session, commande_id: int, client: Utilisateur) -> Commande:
    cmd = db.query(Commande).filter_by(id=commande_id).first()
    if cmd is None:
        raise HTTPException(status_code=404, detail="Commande introuvable")
    if cmd.client_id != client.id:
        raise HTTPException(status_code=403, detail="Cette commande ne vous appartient pas")
    if cmd.statut != StatutCommande.EN_ATTENTE:
        raise HTTPException(
            status_code=409,
            detail=f"Annulation impossible : statut actuel = {cmd.statut.value}",
        )
    cmd.statut = StatutCommande.ANNULEE
    db.commit()
    db.refresh(cmd)
    return cmd


def valider_commande(db: Session, commande_id: int, admin: Utilisateur) -> Commande:
    cmd = db.query(Commande).filter_by(id=commande_id).first()
    if cmd is None:
        raise HTTPException(status_code=404, detail="Commande introuvable")
    if cmd.statut != StatutCommande.EN_ATTENTE:
        raise HTTPException(
            status_code=409,
            detail=f"Validation impossible : statut actuel = {cmd.statut.value}",
        )

    lignes = db.query(LigneCommande).filter_by(commande_id=cmd.id).all()
    # ordre deterministe pour eviter les deadlocks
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
        if p.quantite_stock < l.quantite:
            db.rollback()
            raise HTTPException(
                status_code=409,
                detail=(
                    f"Stock insuffisant pour {p.reference} : "
                    f"{p.quantite_stock} disponible(s), {l.quantite} demande(s)"
                ),
            )

    for l in lignes:
        p = produits[l.produit_id]
        db.add(Mouvement(
            produit_id=p.id,
            type=TypeMouvement.SORTIE,
            quantite=l.quantite,
            delta=-l.quantite,
            motif=f"Validation commande {cmd.numero}",
            reference_doc=cmd.numero,
            cree_par=admin.id,
        ))
        p.quantite_stock -= l.quantite

    cmd.statut = StatutCommande.VALIDEE
    cmd.validee_le = datetime.now(timezone.utc)
    db.commit()
    db.refresh(cmd)
    return cmd


def refuser_commande(db: Session, commande_id: int, admin: Utilisateur) -> Commande:
    cmd = db.query(Commande).filter_by(id=commande_id).first()
    if cmd is None:
        raise HTTPException(status_code=404, detail="Commande introuvable")
    if cmd.statut != StatutCommande.EN_ATTENTE:
        raise HTTPException(
            status_code=409,
            detail=f"Refus impossible : statut actuel = {cmd.statut.value}",
        )
    cmd.statut = StatutCommande.REFUSEE
    db.commit()
    db.refresh(cmd)
    return cmd
