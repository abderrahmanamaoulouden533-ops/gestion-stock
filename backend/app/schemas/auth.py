from pydantic import BaseModel, EmailStr, Field


class LoginIn(BaseModel):
    email: EmailStr
    mot_de_passe: str = Field(min_length=1)


class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str
    nom: str


class RefreshIn(BaseModel):
    refresh_token: str


class RegisterClientIn(BaseModel):
    email: EmailStr
    mot_de_passe: str = Field(min_length=8)
    nom: str = Field(min_length=1, max_length=255)
    telephone: str | None = None
    adresse: str | None = None
