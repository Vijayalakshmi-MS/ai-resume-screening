from datetime import datetime, timedelta

from jose import jwt
from passlib.context import CryptContext

from app.core.config import (SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES)

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: int | None = None) -> str:
    """Create a JWT access token.

    - data: payload to include (will be copied)
    - expires_delta: expiry in minutes; if None uses ACCESS_TOKEN_EXPIRE_MINUTES
    """
    payload = data.copy()

    minutes = expires_delta if expires_delta is not None else ACCESS_TOKEN_EXPIRE_MINUTES
    payload["exp"] = datetime.utcnow() + timedelta(minutes=int(minutes))

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)