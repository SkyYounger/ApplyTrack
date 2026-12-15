from models import User
from security import verify_password, hash_password
from sqlalchemy.orm import Session

DUMMY_HASH = hash_password("dummy-password-not-for-login")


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


if __name__ == "__main__":
    from database import SessionLocal

    with SessionLocal() as db:
        print(
            authenticate_user("test@example.com", "ApplyTrackTest123!", db) is not None
        )

        print(authenticate_user("test@example.com", "WrongPassword", db) is not None)

        print(
            authenticate_user("nonexistent@example.com", "WrongPassword", db)
            is not None
        )
