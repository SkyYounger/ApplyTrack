from typing import Annotated

from database import get_db
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from models import User
from security import decode_access_token, hash_password, verify_password
from sqlalchemy.orm import Session

DUMMY_HASH = hash_password("dummy-password-not-for-login")
bearer_scheme = HTTPBearer()

BearerToken = Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)]


def authenticate_user(
    email: str,
    password: str,
    db: Session,
) -> User | None:
    email = email.lower()

    user = db.query(User).filter(User.email == email).first()

    if user is None:
        verify_password(password, DUMMY_HASH)
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    return user


def get_current_user(
    credentials: BearerToken,
    db: Annotated[Session, Depends(get_db)],
) -> User:
    token = credentials.credentials

    user_id = decode_access_token(token)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).filter(User.id == user_id).first()

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user
