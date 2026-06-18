from typing import Generator

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

from app.core.database import SessionLocal
from app.core.config import SECRET_KEY, ALGORITHM
from app.services.auth_service import get_user_by_email

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_db() -> Generator:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def get_current_user(token: str = Depends(oauth2_scheme), db=Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = get_user_by_email(db, email)
    if user is None:
        raise credentials_exception

    return user


def require_admin(current_user=Depends(get_current_user)):
    if getattr(current_user, "role", None) != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin privileges required")

    return current_user


def require_hr(current_user=Depends(get_current_user)):
    if getattr(current_user, "role", None) != "HR":
        raise HTTPException(status_code=403, detail="HR privileges required")

    return current_user


def require_cto(current_user=Depends(get_current_user)):
    if getattr(current_user, "role", None) != "CTO":
        raise HTTPException(status_code=403, detail="CTO privileges required")

    return current_user


def require_candidate(current_user=Depends(get_current_user)):
    if getattr(current_user, "role", None) != "CANDIDATE":
        raise HTTPException(status_code=403, detail="Candidate privileges required")

    return current_user