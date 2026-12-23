from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Categorie(Base):
    __tablename__ = "categorie"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    supprime: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    supprime_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
