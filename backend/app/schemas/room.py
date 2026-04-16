from pydantic import Field

from app.schemas.common import AreaValue, MoneyAmount, SchemaModel, TimestampedReadModel


class RoomBase(SchemaModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None
    area_sqm: AreaValue | None = None
    default_monthly_rent: MoneyAmount
    default_electricity_unit_price: MoneyAmount
    default_water_unit_price: MoneyAmount
    is_active: bool = True


class RoomCreate(RoomBase):
    pass


class RoomUpdate(SchemaModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    area_sqm: AreaValue | None = None
    default_monthly_rent: MoneyAmount | None = None
    default_electricity_unit_price: MoneyAmount | None = None
    default_water_unit_price: MoneyAmount | None = None
    is_active: bool | None = None


class RoomRead(TimestampedReadModel):
    owner_id: int
    name: str
    description: str | None
    area_sqm: AreaValue | None
    default_monthly_rent: MoneyAmount
    default_electricity_unit_price: MoneyAmount
    default_water_unit_price: MoneyAmount
    is_active: bool
