from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, DateTime, Integer, Numeric, ForeignKey, Enum as SAEnum, func
from sqlalchemy.orm import Mapped, mapped_column

from app.enums import StatutCommande
from app.models.base import Base


class Commande(Base):
    __tablename__ = "commande"

    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    client_id: Mapped[int] = mapped_column(
        ForeignKey("utilisateur.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    statut: Mapped[StatutCommande] = mapped_column(
        SAEnum(StatutCommande, name="statut_commande", native_enum=False, length=20),
        default=StatutCommande.EN_ATTENTE,
        nullable=False,
    )
    cree_le: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    validee_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class LigneCommande(Base):
    __tablename__ = "ligne_commande"

    id: Mapped[int] = mapped_column(primary_key=True)
    commande_id: Mapped[int] = mapped_column(
        ForeignKey("commande.id", ondelete="CASCADE"), index=True, nullable=False
    )
    produit_id: Mapped[int] = mapped_column(
        ForeignKey("produit.id", ondelete="RESTRICT"), nullable=False
    )
    quantite: Mapped[int] = mapped_column(Integer, nullable=False)
    prix_unitaire: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
