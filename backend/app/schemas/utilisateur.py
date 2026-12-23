from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.enums import RoleUtilisateur


class UtilisateurCreate(BaseModel):
    email: EmailStr
    mot_de_passe: str = Field(min_length=8)
    nom: str = Field(min_length=1, max_length=255)
    telephone: str | None = None
    adresse: str | None = None
    role: RoleUtilisateur = RoleUtilisateur.CLIENT


class UtilisateurUpdate(BaseModel):
    nom: str | None = Field(default=None, max_length=255)
    telephone: str | None = None
    adresse: str | None = None
    actif: bool | None = None
    role: RoleUtilisateur | None = None


class UtilisateurOut(BaseModel):
    id: int
    email: str
    nom: str
    telephone: str | None
    adresse: str | None
    role: RoleUtilisateur
    actif: bool
    cree_le: datetime

    model_config = {"from_attributes": True}


class MeUpdateIn(BaseModel):
    nom: str | None = None
    telephone: str | None = None
    adresse: str | None = None


class MeChangePasswordIn(BaseModel):
    ancien_mot_de_passe: str
    nouveau_mot_de_passe: str = Field(min_length=8)
