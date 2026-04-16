from typing import Annotated

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.user import User
from app.core.security import get_token_subject
from app.db.session import get_db

DBSession = Annotated[Session, Depends(get_db)]
TokenSubject = Annotated[str, Depends(get_token_subject)]


def get_current_user(db: DBSession, token_subject: TokenSubject) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        user_id = int(token_subject)
    except ValueError as exc:
        raise credentials_exception from exc

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise credentials_exception

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*roles: UserRole):
    def dependency(current_user: CurrentUser) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions.",
            )

        return current_user

    return dependency


CurrentOwner = Annotated[User, Depends(require_roles(UserRole.OWNER))]
CurrentTenant = Annotated[User, Depends(require_roles(UserRole.TENANT))]
