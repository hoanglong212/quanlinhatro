from pydantic import EmailStr, Field

from app.models.enums import UserRole
from app.schemas.common import SchemaModel, TimestampedReadModel


class UserBase(SchemaModel):
    full_name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=32)
    role: UserRole = UserRole.OWNER
    is_active: bool = True


class UserCreate(UserBase):
    password: str = Field(min_length=6, max_length=255)


class UserUpdate(SchemaModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=32)
    password: str | None = Field(default=None, min_length=6, max_length=255)
    role: UserRole | None = None
    is_active: bool | None = None


class UserRead(TimestampedReadModel):
    full_name: str
    email: EmailStr
    phone: str | None
    role: UserRole
    is_active: bool


class TenantOptionRead(SchemaModel):
    id: int
    full_name: str
    email: EmailStr
    phone: str | None
