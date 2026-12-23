from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.enums import TypeMouvement
from app.models import Mouvement, Produit, Utilisateur
from app.schemas.mouvement import MouvementCreate


def create_mouvement(db: Session, data: MouvementCreate, user: Utilisateur) -> tuple[Mouvement, Produit]:
    produit = (
        db.query(Produit)
        .filter_by(id=data.produit_id, supprime=False)
        .with_for_update()
        .first()
    )
    if produit is None:
        raise HTTPException(status_code=404, detail="Produit introuvable")

    if data.type == TypeMouvement.ENTREE:
        if data.quantite <= 0:
            raise HTTPException(status_code=422, detail="Quantite > 0 requise pour une entree")
        delta = data.quantite
        nouveau_stock = produit.quantite_stock + delta
    elif data.type == TypeMouvement.SORTIE:
        if data.quantite <= 0:
            raise HTTPException(status_code=422, detail="Quantite > 0 requise pour une sortie")
        if data.quantite > produit.quantite_stock:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"Stock insuffisant : {produit.quantite_stock} disponible(s), "
                    f"{data.quantite} demande(s)"
                ),
            )
        delta = -data.quantite
        nouveau_stock = produit.quantite_stock + delta
    elif data.type == TypeMouvement.AJUSTEMENT:
        if not data.motif or not data.motif.strip():
            raise HTTPException(status_code=422, detail="Motif obligatoire pour un ajustement")
        if data.quantite < 0:
            raise HTTPException(status_code=422, detail="Quantite constatee doit etre >= 0")
        delta = data.quantite - produit.quantite_stock
        if delta == 0:
            raise HTTPException(status_code=422, detail="Aucun changement : stock identique")
        nouveau_stock = data.quantite
    else:
        raise HTTPException(status_code=422, detail="Type de mouvement invalide")

    mv = Mouvement(
        produit_id=produit.id,
        type=data.type,
        quantite=data.quantite,
        delta=delta,
        motif=data.motif,
        reference_doc=data.reference_doc,
        cree_par=user.id,
    )
    db.add(mv)
    produit.quantite_stock = nouveau_stock
    db.commit()
    db.refresh(mv)
    db.refresh(produit)
    return mv, produit
