from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class FournisseurProduit(Base):
    __tablename__ = "fournisseur_produit"

    fournisseur_id: Mapped[int] = mapped_column(
        ForeignKey("utilisateur.id", ondelete="CASCADE"), primary_key=True
    )
    produit_id: Mapped[int] = mapped_column(
        ForeignKey("produit.id", ondelete="CASCADE"), primary_key=True
    )
