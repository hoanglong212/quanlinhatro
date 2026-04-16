from pydantic import Field

from app.models.enums import MessageSenderType
from app.schemas.common import SchemaModel, TimestampedReadModel


class MessageBase(SchemaModel):
    invoice_id: int
    sender_user_id: int | None = None
    sender_type: MessageSenderType
    sender_name: str = Field(min_length=1, max_length=255)
    body: str = Field(min_length=1)


class MessageCreate(MessageBase):
    pass


class MessageUpdate(SchemaModel):
    body: str = Field(min_length=1)


class MessageRead(TimestampedReadModel):
    invoice_id: int
    sender_user_id: int | None
    sender_type: MessageSenderType
    sender_name: str
    body: str
