from fastapi import APIRouter, Depends, HTTPException, Response, Request, Cookie
from sqlalchemy.orm import Session
from db.database import get_db
from schemas.userCreation import UserCreation
from schemas.demandeRefreshToken import DemandeRefreshToken
from schemas.userInfo import UserInfo
from models.user import Role, User
from .hashing import hash_password, verify_password
from .jwt import create_access_token, create_refresh_token, decode_refresh_token, decode_access_token

router = APIRouter()


@router.post("/register/")
def register(user: UserCreation, db: Session = Depends(get_db)):
    user.password = hash_password(user.password)
    db_user = User(
        login=user.login,
        email=user.email,
        password=user.password,
        role=Role.USER
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return {"message": "Utilisateur créé", "login": db_user.login}


@router.post("/login/")
def login(user: UserInfo, response: Response, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(
        User.login == user.login
    ).first()
    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token({"sub": str(db_user.id), "type": "access"})
    refresh_token = create_refresh_token({"sub": str(db_user.id), "type": "refresh"})
    response.set_cookie(
        key='access_token',
        value=access_token,
        httponly=True,
        secure=False
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="Lax"
    )
    return {"message": "Connecté !"}
    #return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}


@router.post("/refresh/")
def refresh_token(rquest: Request, response: Response, data: DemandeRefreshToken, db: Session = Depends(get_db)):
    refresh_token = data.refresh_token
    payload = decode_refresh_token(refresh_token)
    if not payload:
        raise HTTPException(status_code=401, detail="Refresh token invalide")

    id_user = payload["sub"]
    db_user = db.query(User).filter(User.id == id_user).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="Utilisateur inconnu")

    access_token = create_access_token({"sub": str(db_user.id), "type": "access"})
    refresh_token = create_refresh_token({"sub": str(db_user.id), "type": "refresh"})

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,
        samesite="Lax"
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="Lax"
    )

    return {"message": "Connecté !"}
    # return {
    #     "access_token": access_token,
    #     "refresh_token": refresh_token,
    #     "token_type": "bearer",
    # }

@router.get("/me/")
def get_me( access_token: str = Cookie(None)):
    if not access_token:
        raise HTTPException(status_code=401, detail="Non connecté")
    try:
        payload = decode_access_token(access_token)
        return {"username": payload["sub"]}
    except Exception:
        raise HTTPException(status_code=401, detail="Token invalide")

@router.post('/logout/')
def logout(response: Response):
    response.delete_cookie('access_token')
    response.delete_cookie('refresh_token')
    return {'message' : 'Logged oout !'}
