from enum import Enum

from sqlalchemy import Enum as SQLAlchemyEnum


class ContractStatus(str, Enum):
    ACTIVE = "active"
    ENDED = "ended"
    CANCELLED = "cancelled"


class UserRole(str, Enum):
    OWNER = "owner"
    TENANT = "tenant"


class PaymentStatus(str, Enum):
    UNPAID = "unpaid"
    PENDING_CONFIRMATION = "pending_confirmation"
    PAID = "paid"


class InvoiceItemType(str, Enum):
    ROOM_RENT = "room_rent"
    ELECTRICITY = "electricity"
    WATER = "water"
    OTHER = "other"


class MessageSenderType(str, Enum):
    OWNER = "owner"
    TENANT = "tenant"


def enum_values(enum_cls: type[Enum]) -> list[str]:
    return [str(member.value) for member in enum_cls]


def build_enum(enum_cls: type[Enum], *, length: int = 50) -> SQLAlchemyEnum:
    return SQLAlchemyEnum(
        enum_cls,
        values_callable=enum_values,
        native_enum=False,
        length=length,
    )
