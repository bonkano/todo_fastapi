from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from core.logging_config import get_logger
from db.database import get_db
from models.user import User
from .jwt import decode_access_token

logger = get_logger("auth.dependencies")


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Récupère l'utilisateur authentifié à partir du cookie HttpOnly access_token."""
    token = request.cookies.get("access_token")
    if not token:
        logger.debug("Accès refusé (%s %s) : cookie access_token absent", request.method, request.url.path)
        raise HTTPException(status_code=401, detail="Invalid token")

    payload = decode_access_token(token)
    if not payload:
        logger.warning("Accès refusé (%s %s) : token invalide ou expiré", request.method, request.url.path)
        raise HTTPException(status_code=401, detail="Invalid token")

    raw_user_id = payload.get("sub")
    try:
        user_id = int(raw_user_id)
    except (TypeError, ValueError):
        logger.warning("Accès refusé : claim 'sub' invalide dans le token")
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        logger.warning("Accès refusé : utilisateur id=%s introuvable", user_id)
        raise HTTPException(status_code=401, detail="User not found")

    return user
