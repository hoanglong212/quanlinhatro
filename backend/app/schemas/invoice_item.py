from pydantic import Field

from app.models.enums import InvoiceItemType
from app.schemas.common import MoneyAmount, SchemaModel, TimestampedReadModel


class InvoiceItemBase(SchemaModel):
    item_type: InvoiceItemType
    description: str = Field(min_length=1)
    quantity: MoneyAmount
    unit: str | None = Field(default=None, max_length=50)
    unit_price: MoneyAmount
    line_total: MoneyAmount
    sort_order: int = 0


class InvoiceItemCreate(InvoiceItemBase):
    invoice_id: int


class InvoiceItemUpdate(SchemaModel):
    sort_order: int | None = None


class InvoiceItemRead(TimestampedReadModel):
    invoice_id: int
    item_type: InvoiceItemType
    description: str
    quantity: MoneyAmount
    unit: str | None
    unit_price: MoneyAmount
    line_total: MoneyAmount
    sort_order: int
