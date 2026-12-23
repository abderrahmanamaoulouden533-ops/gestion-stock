from pydantic import BaseModel, Field


class CategorieCreate(BaseModel):
    nom: str = Field(min_length=1, max_length=255)


class CategorieUpdate(BaseModel):
    nom: str = Field(min_length=1, max_length=255)


class CategorieOut(BaseModel):
    id: int
    nom: str

    model_config = {"from_attributes": True}
