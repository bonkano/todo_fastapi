from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from core.config import settings
from core.logging_config import get_logger
from db.database import get_db
from models.user import Role, User
from schemas.demandeRefreshToken import DemandeRefreshToken
from schemas.userCreation import UserCreation
from schemas.userInfo import UserInfo
from .hashing import hash_password, verify_password
from .jwt import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
)

logger = get_logger("auth.routes")
router = APIRouter()


def _set_auth_cookies(response: Response, user_id: int) -> None:
    access_token = create_access_token({"sub": str(user_id)})
    refresh_token = create_refresh_token({"sub": str(user_id)})

    cookie_options = {
        "httponly": True,
        "secure": settings.COOKIE_SECURE,
        "samesite": settings.COOKIE_SAMESITE,
    }
    response.set_cookie(key="access_token", value=access_token, **cookie_options)
    response.set_cookie(key="refresh_token", value=refresh_token, **cookie_options)


@router.post("/register/")
def register(user: UserCreation, db: Session = Depends(get_db)):
    if not user.login or not user.email or not user.password:
        raise HTTPException(status_code=400, detail="Login, email et mot de passe requis")

    existing = (
        db.query(User)
        .filter(or_(User.login == user.login, User.email == user.email))
        .first()
    )
    if existing:
        logger.warning("Tentative d'inscription avec login/email déjà utilisé : login=%s", user.login)
        raise HTTPException(status_code=409, detail="Ce login ou cet email est déjà utilisé")

    hashed_password = hash_password(user.password)
    db_user = User(
        login=user.login,
        email=user.email,
        password=hashed_password,
        role=Role.USER,
    )
    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
    except IntegrityError:
        db.rollback()
        logger.warning("Conflit d'unicité lors de l'inscription : login=%s", user.login)
        raise HTTPException(status_code=409, detail="Ce login ou cet email est déjà utilisé")
    except Exception:
        db.rollback()
        logger.exception("Erreur interne lors de l'inscription de login=%s", user.login)
        raise HTTPException(status_code=500, detail="Erreur interne")

    logger.info("Nouvel utilisateur créé : id=%s login=%s", db_user.id, db_user.login)
    return {"message": "Utilisateur créé", "login": db_user.login}


@router.post("/login/")
def login(user: UserInfo, response: Response, db: Session = Depends(get_db)):
    if not user.login or not user.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    db_user = db.query(User).filter(User.login == user.login).first()
    if not db_user or not verify_password(user.password, db_user.password):
        logger.warning("Échec de connexion pour login=%s", user.login)
        raise HTTPException(status_code=401, detail="Invalid credentials")

    _set_auth_cookies(response, db_user.id)
    logger.info("Connexion réussie : id=%s login=%s", db_user.id, db_user.login)
    return {"message": "Connecté !"}


@router.post("/refresh/")
def refresh_token(
    request: Request,
    response: Response,
    data: DemandeRefreshToken | None = None,
    db: Session = Depends(get_db),
):
    token = (data.refresh_token if data else None) or request.cookies.get("refresh_token")
    if not token:
        logger.debug("Rafraîchissement refusé : refresh_token absent")
        raise HTTPException(status_code=401, detail="Refresh token invalide")

    payload = decode_refresh_token(token)
    if not payload:
        logger.warning("Rafraîchissement refusé : refresh_token invalide ou expiré")
        raise HTTPException(status_code=401, detail="Refresh token invalide")

    try:
        id_user = int(payload["sub"])
    except (KeyError, TypeError, ValueError):
        logger.warning("Rafraîchissement refusé : claim 'sub' invalide")
        raise HTTPException(status_code=401, detail="Refresh token invalide")

    db_user = db.query(User).filter(User.id == id_user).first()
    if not db_user:
        logger.warning("Rafraîchissement refusé : utilisateur id=%s inconnu", id_user)
        raise HTTPException(status_code=401, detail="Utilisateur inconnu")

    _set_auth_cookies(response, db_user.id)
    logger.info("Tokens rafraîchis : user_id=%s", db_user.id)
    return {"message": "Connecté !"}


@router.get("/me/")
def get_me(access_token: str | None = Cookie(None)):
    if not access_token:
        raise HTTPException(status_code=401, detail="Non connecté")

    payload = decode_access_token(access_token)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=401, detail="Token invalide")

    return {"username": payload["sub"]}


@router.post("/logout/")
def logout(response: Response):
    cookie_options = {
        "httponly": True,
        "secure": settings.COOKIE_SECURE,
        "samesite": settings.COOKIE_SAMESITE,
    }
    response.delete_cookie("access_token", **cookie_options)
    response.delete_cookie("refresh_token", **cookie_options)
    logger.info("Déconnexion effectuée")
    return {"message": "Logged out !"}
