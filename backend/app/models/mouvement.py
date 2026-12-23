from datetime import datetime
from sqlalchemy import String, DateTime, Integer, ForeignKey, Enum as SAEnum, func
from sqlalchemy.orm import Mapped, mapped_column

from app.enums import TypeMouvement
from app.models.base import Base


class Mouvement(Base):
    __tablename__ = "mouvement"

    id: Mapped[int] = mapped_column(primary_key=True)
    produit_id: Mapped[int] = mapped_column(
        ForeignKey("produit.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    type: Mapped[TypeMouvement] = mapped_column(
        SAEnum(TypeMouvement, name="type_mouvement", native_enum=False, length=20),
        nullable=False,
    )
    quantite: Mapped[int] = mapped_column(Integer, nullable=False)
    delta: Mapped[int] = mapped_column(Integer, nullable=False)
    motif: Mapped[str | None] = mapped_column(String(500), nullable=True)
    reference_doc: Mapped[str | None] = mapped_column(String(100), nullable=True)
    cree_par: Mapped[int] = mapped_column(
        ForeignKey("utilisateur.id", ondelete="RESTRICT"), nullable=False
    )
    cree_le: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
