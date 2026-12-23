from datetime import date, datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_admin
from app.enums import TypeMouvement
from app.models import Mouvement, Produit, Utilisateur
from app.schemas.mouvement import MouvementCreate, MouvementOut, MouvementPage
from app.services.stock_service import create_mouvement

router = APIRouter(prefix="/mouvements", tags=["Mouvements"])


@router.post("", response_model=MouvementOut, status_code=201)
def post_mouvement(
    data: MouvementCreate,
    db: Session = Depends(get_db),
    admin: Utilisateur = Depends(require_admin),
):
    mv, produit = create_mouvement(db, data, admin)
    return MouvementOut(
        id=mv.id,
        produit_id=mv.produit_id,
        produit_reference=produit.reference,
        produit_designation=produit.designation,
        type=mv.type,
        quantite=mv.quantite,
        delta=mv.delta,
        motif=mv.motif,
        reference_doc=mv.reference_doc,
        cree_par=mv.cree_par,
        cree_par_nom=admin.nom,
        cree_le=mv.cree_le,
    )


@router.get("", response_model=MouvementPage)
def list_mouvements(
    produit_id: int | None = Query(default=None),
    type: TypeMouvement | None = Query(default=None),
    date_debut: date | None = Query(default=None),
    date_fin: date | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: Utilisateur = Depends(require_admin),
):
    query = db.query(Mouvement)
    if produit_id is not None:
        query = query.filter(Mouvement.produit_id == produit_id)
    if type is not None:
        query = query.filter(Mouvement.type == type)
    if date_debut is not None:
        dt = datetime.combine(date_debut, time.min).replace(tzinfo=timezone.utc)
        query = query.filter(Mouvement.cree_le >= dt)
    if date_fin is not None:
        dt = datetime.combine(date_fin + timedelta(days=1), time.min).replace(tzinfo=timezone.utc)
        query = query.filter(Mouvement.cree_le < dt)

    total = query.count()
    items = (
        query.order_by(Mouvement.cree_le.desc(), Mouvement.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    pids = {m.produit_id for m in items}
    uids = {m.cree_par for m in items}
    produit_map = (
        {p.id: p for p in db.query(Produit).filter(Produit.id.in_(pids)).all()}
        if pids
        else {}
    )
    user_map = (
        {u.id: u for u in db.query(Utilisateur).filter(Utilisateur.id.in_(uids)).all()}
        if uids
        else {}
    )

    items_out = []
    for m in items:
        p = produit_map.get(m.produit_id)
        u = user_map.get(m.cree_par)
        items_out.append(
            MouvementOut(
                id=m.id,
                produit_id=m.produit_id,
                produit_reference=p.reference if p else None,
                produit_designation=p.designation if p else None,
                type=m.type,
                quantite=m.quantite,
                delta=m.delta,
                motif=m.motif,
                reference_doc=m.reference_doc,
                cree_par=m.cree_par,
                cree_par_nom=u.nom if u else None,
                cree_le=m.cree_le,
            )
        )
    pages = (total + limit - 1) // limit if limit else 0
    return MouvementPage(
        items=items_out,
        total=total,
        page=page,
        limit=limit,
        pages=pages,
    )
