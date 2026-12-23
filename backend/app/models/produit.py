from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, Boolean, DateTime, Integer, Numeric, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Produit(Base):
    __tablename__ = "produit"

    id: Mapped[int] = mapped_column(primary_key=True)
    reference: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    designation: Mapped[str] = mapped_column(String(255), nullable=False)
    categorie_id: Mapped[int] = mapped_column(
        ForeignKey("categorie.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    prix_vente: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    quantite_stock: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    seuil_min: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    supprime: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    supprime_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
