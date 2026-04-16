from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import get_password_hash, verify_password
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.auth import RegisterRequest
from app.services.db_errors import is_duplicate_email_error


class EmailAlreadyExistsError(Exception):
    pass


def normalize_email(email: str) -> str:
    return email.strip().lower()


def get_user_by_email(db: Session, email: str) -> User | None:
    normalized_email = normalize_email(email)
    statement = select(User).where(User.email == normalized_email)
    return db.scalar(statement)


def create_user(db: Session, payload: RegisterRequest) -> User:
    user = User(
        full_name=payload.full_name,
        email=normalize_email(payload.email),
        phone=payload.phone,
        password_hash=get_password_hash(payload.password),
        role=UserRole.OWNER,
    )
    db.add(user)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_duplicate_email_error(exc):
            raise EmailAlreadyExistsError from exc
        raise

    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = get_user_by_email(db, email)
    if user is None or not user.is_active:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user
