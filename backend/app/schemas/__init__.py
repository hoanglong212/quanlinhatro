from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.contract import ContractCreate, ContractRead, ContractUpdate
from app.schemas.invoice import InvoiceCreate, InvoiceGenerateRequest, InvoicePublicRead, InvoiceRead, InvoiceUpdate
from app.schemas.invoice_item import InvoiceItemCreate, InvoiceItemRead, InvoiceItemUpdate
from app.schemas.message import MessageCreate, MessageRead, MessageUpdate
from app.schemas.meter_reading import MeterReadingCreate, MeterReadingRead, MeterReadingUpdate
from app.schemas.room import RoomCreate, RoomRead, RoomUpdate
from app.schemas.user import UserCreate, UserRead, UserUpdate

__all__ = [
    "RegisterRequest",
    "LoginRequest",
    "TokenResponse",
    "UserCreate",
    "UserRead",
    "UserUpdate",
    "RoomCreate",
    "RoomRead",
    "RoomUpdate",
    "ContractCreate",
    "ContractRead",
    "ContractUpdate",
    "MeterReadingCreate",
    "MeterReadingRead",
    "MeterReadingUpdate",
    "InvoiceCreate",
    "InvoiceGenerateRequest",
    "InvoiceRead",
    "InvoicePublicRead",
    "InvoiceUpdate",
    "InvoiceItemCreate",
    "InvoiceItemRead",
    "InvoiceItemUpdate",
    "MessageCreate",
    "MessageRead",
    "MessageUpdate",
]
