from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, Text, Enum as SAEnum, func
from sqlalchemy.orm import Mapped, mapped_column

from app.enums import RoleUtilisateur
from app.models.base import Base


class Utilisateur(Base):
    __tablename__ = "utilisateur"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    mot_de_passe_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    nom: Mapped[str] = mapped_column(String(255), nullable=False)
    telephone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    adresse: Mapped[str | None] = mapped_column(Text, nullable=True)
    role: Mapped[RoleUtilisateur] = mapped_column(
        SAEnum(RoleUtilisateur, name="role_utilisateur", native_enum=False, length=20),
        nullable=False,
    )
    actif: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    supprime: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    cree_le: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    supprime_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
