from decimal import Decimal

from pydantic import BaseModel, Field


class ProduitCreate(BaseModel):
    reference: str = Field(min_length=1, max_length=100)
    designation: str = Field(min_length=1, max_length=255)
    categorie_id: int
    prix_vente: Decimal = Field(ge=0)
    seuil_min: int = Field(default=0, ge=0)


class ProduitUpdate(BaseModel):
    designation: str | None = Field(default=None, max_length=255)
    categorie_id: int | None = None
    prix_vente: Decimal | None = Field(default=None, ge=0)
    seuil_min: int | None = Field(default=None, ge=0)


class ProduitOut(BaseModel):
    id: int
    reference: str
    designation: str
    categorie_id: int
    categorie_nom: str | None = None
    prix_vente: Decimal
    quantite_stock: int
    seuil_min: int
    en_alerte: bool = False


class ProduitPage(BaseModel):
    items: list[ProduitOut]
    total: int
    page: int
    limit: int
    pages: int


class ProduitCatalogueOut(BaseModel):
    id: int
    reference: str
    designation: str
    categorie_id: int
    categorie_nom: str | None = None
    prix_vente: Decimal
    disponible: bool
    quantite_stock: int | None = None
    en_alerte: bool | None = None


class CataloguePage(BaseModel):
    items: list[ProduitCatalogueOut]
    total: int
    page: int
    limit: int
    pages: int
