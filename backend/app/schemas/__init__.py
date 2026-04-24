from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.contract import ContractCreate, ContractRead, ContractUpdate
from app.schemas.dashboard import DashboardSummaryRead
from app.schemas.invoice import InvoiceCreate, InvoiceGenerateRequest, InvoicePublicRead, InvoiceRead, InvoiceUpdate
from app.schemas.invoice_item import InvoiceItemCreate, InvoiceItemRead, InvoiceItemUpdate
from app.schemas.maintenance_note import MaintenanceNoteCreate, MaintenanceNoteRead, MaintenanceNoteUpdate
from app.schemas.message import MessageCreate, MessageRead, MessageUpdate
from app.schemas.meter_reading import MeterReadingCreate, MeterReadingRead, MeterReadingUpdate
from app.schemas.room import RoomCreate, RoomRead, RoomUpdate
from app.schemas.user import TenantOptionRead, UserCreate, UserRead, UserUpdate

__all__ = [
    "RegisterRequest",
    "LoginRequest",
    "TokenResponse",
    "UserCreate",
    "UserRead",
    "UserUpdate",
    "TenantOptionRead",
    "RoomCreate",
    "RoomRead",
    "RoomUpdate",
    "ContractCreate",
    "ContractRead",
    "ContractUpdate",
    "DashboardSummaryRead",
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
    "MaintenanceNoteCreate",
    "MaintenanceNoteRead",
    "MaintenanceNoteUpdate",
    "MessageCreate",
    "MessageRead",
    "MessageUpdate",
]
