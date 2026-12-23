from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.enums import StatutCommande


class LigneCommandeIn(BaseModel):
    produit_id: int
    quantite: int = Field(ge=1)


class CommandeCreate(BaseModel):
    lignes: list[LigneCommandeIn] = Field(min_length=1)


class LigneCommandeOut(BaseModel):
    id: int
    produit_id: int
    produit_reference: str | None = None
    produit_designation: str | None = None
    quantite: int
    prix_unitaire: Decimal
    sous_total: Decimal


class CommandeOut(BaseModel):
    id: int
    numero: str
    client_id: int
    client_nom: str | None = None
    statut: StatutCommande
    cree_le: datetime
    validee_le: datetime | None
    lignes: list[LigneCommandeOut]
    total: Decimal


class CommandePage(BaseModel):
    items: list[CommandeOut]
    total: int
    page: int
    limit: int
    pages: int
