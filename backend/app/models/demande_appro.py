from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, DateTime, Integer, Numeric, ForeignKey, Enum as SAEnum, func
from sqlalchemy.orm import Mapped, mapped_column

from app.enums import StatutDemandeAppro
from app.models.base import Base


class DemandeAppro(Base):
    __tablename__ = "demande_appro"

    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    fournisseur_id: Mapped[int] = mapped_column(
        ForeignKey("utilisateur.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    statut: Mapped[StatutDemandeAppro] = mapped_column(
        SAEnum(StatutDemandeAppro, name="statut_demande_appro", native_enum=False, length=20),
        default=StatutDemandeAppro.ENVOYEE,
        nullable=False,
    )
    delai_propose: Mapped[str | None] = mapped_column(String(100), nullable=True)
    prix_propose: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    motif_refus: Mapped[str | None] = mapped_column(String(500), nullable=True)
    cree_le: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class LigneAppro(Base):
    __tablename__ = "ligne_appro"

    id: Mapped[int] = mapped_column(primary_key=True)
    demande_id: Mapped[int] = mapped_column(
        ForeignKey("demande_appro.id", ondelete="CASCADE"), index=True, nullable=False
    )
    produit_id: Mapped[int] = mapped_column(
        ForeignKey("produit.id", ondelete="RESTRICT"), nullable=False
    )
    quantite: Mapped[int] = mapped_column(Integer, nullable=False)
