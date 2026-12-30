from fastapi import Depends, HTTPException, Request
from fastapi.security.api_key import APIKeyHeader
from sqlalchemy.orm import Session
from db.database import get_db
from models.user import User
from .jwt import decode_access_token

api_key_header = APIKeyHeader(name="Authorization")

def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    #if token.startswith("Bearer "):
    #    token = token[7:]
    token = request.cookies.get('access_token')
    if not token:
        raise HTTPException(status_code=401, detail="Invalid token")
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user