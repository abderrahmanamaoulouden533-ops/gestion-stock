from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.enums import RoleUtilisateur
from app.models import Utilisateur
from app.security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Utilisateur:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Non authentifie")
    payload = decode_token(credentials.credentials)
    if payload is None or payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Token invalide ou expire")
    email = payload.get("sub")
    user = db.query(Utilisateur).filter_by(email=email, supprime=False).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Utilisateur introuvable")
    if not user.actif:
        raise HTTPException(status_code=403, detail="Compte desactive")
    return user


def require_role(*roles: RoleUtilisateur):
    def checker(user: Utilisateur = Depends(get_current_user)) -> Utilisateur:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Acces refuse")
        return user

    return checker


require_admin = require_role(RoleUtilisateur.ADMIN)
