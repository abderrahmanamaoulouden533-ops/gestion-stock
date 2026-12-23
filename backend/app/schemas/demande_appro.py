from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

from app.enums import StatutDemandeAppro


class LigneApproIn(BaseModel):
    produit_id: int
    quantite: int = Field(ge=1)


class DemandeApproCreate(BaseModel):
    fournisseur_id: int
    lignes: list[LigneApproIn] = Field(min_length=1)


class DemandeApproRepondreIn(BaseModel):
    decision: Literal["ACCEPTEE", "REFUSEE"]
    delai_propose: str | None = Field(default=None, max_length=100)
    prix_propose: Decimal | None = Field(default=None, ge=0)
    motif_refus: str | None = Field(default=None, max_length=500)


class LigneApproOut(BaseModel):
    id: int
    produit_id: int
    produit_reference: str | None = None
    produit_designation: str | None = None
    quantite: int


class DemandeApproOut(BaseModel):
    id: int
    numero: str
    fournisseur_id: int
    fournisseur_nom: str | None = None
    statut: StatutDemandeAppro
    delai_propose: str | None
    prix_propose: Decimal | None
    motif_refus: str | None
    cree_le: datetime
    lignes: list[LigneApproOut]


class DemandeApproPage(BaseModel):
    items: list[DemandeApproOut]
    total: int
    page: int
    limit: int
    pages: int
