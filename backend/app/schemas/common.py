from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class SchemaModel(BaseModel):
    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)


MoneyAmount = Annotated[
    Decimal,
    Field(ge=Decimal("0"), max_digits=12, decimal_places=2),
]
MeterValue = Annotated[
    Decimal,
    Field(ge=Decimal("0"), max_digits=12, decimal_places=2),
]
AreaValue = Annotated[
    Decimal,
    Field(ge=Decimal("0"), max_digits=8, decimal_places=2),
]


class TimestampedReadModel(SchemaModel):
    id: int
    created_at: datetime
    updated_at: datetime
