from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.user import User


def list_tenant_users(db: Session) -> list[User]:
    statement = (
        select(User)
        .where(User.role == UserRole.TENANT, User.is_active.is_(True))
        .order_by(User.full_name.asc(), User.id.asc())
    )
    return list(db.scalars(statement).all())
