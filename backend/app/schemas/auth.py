from pydantic import ConfigDict, EmailStr, Field

from app.schemas.common import SchemaModel
from app.schemas.user import UserRead


class RegisterRequest(SchemaModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
        extra="forbid",
    )

    full_name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=32)
    password: str = Field(min_length=6, max_length=255)


class LoginRequest(SchemaModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=255)


class TokenResponse(SchemaModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
