from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base
from app.models.enums import UserRole, build_enum
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.contract import Contract
    from app.models.message import Message
    from app.models.room import Room


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        build_enum(UserRole, length=16),
        default=UserRole.OWNER,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    rooms: Mapped[list["Room"]] = relationship(
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    tenant_contracts: Mapped[list["Contract"]] = relationship(back_populates="tenant")
    sent_messages: Mapped[list["Message"]] = relationship(back_populates="sender_user")
