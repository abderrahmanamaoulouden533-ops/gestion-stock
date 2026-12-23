from datetime import datetime

from pydantic import BaseModel, Field

from app.enums import TypeMouvement


class MouvementCreate(BaseModel):
    produit_id: int
    type: TypeMouvement
    quantite: int = Field(ge=0)
    motif: str | None = Field(default=None, max_length=500)
    reference_doc: str | None = Field(default=None, max_length=100)


class MouvementOut(BaseModel):
    id: int
    produit_id: int
    produit_reference: str | None = None
    produit_designation: str | None = None
    type: TypeMouvement
    quantite: int
    delta: int
    motif: str | None
    reference_doc: str | None
    cree_par: int
    cree_par_nom: str | None = None
    cree_le: datetime


class MouvementPage(BaseModel):
    items: list[MouvementOut]
    total: int
    page: int
    limit: int
    pages: int
