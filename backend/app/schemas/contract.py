from datetime import date
from decimal import Decimal

from pydantic import EmailStr, model_validator

from app.models.enums import ContractStatus
from app.schemas.common import MoneyAmount, SchemaModel, TimestampedReadModel


class ContractBase(SchemaModel):
    room_id: int
    tenant_id: int
    start_date: date
    end_date: date | None = None
    status: ContractStatus = ContractStatus.ACTIVE
    monthly_rent: MoneyAmount
    deposit_amount: MoneyAmount = Decimal("0.00")
    electricity_unit_price: MoneyAmount
    water_unit_price: MoneyAmount
    note: str | None = None

    @model_validator(mode="after")
    def validate_date_range(self) -> "ContractBase":
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("end_date must be greater than or equal to start_date")
        return self


class ContractCreate(ContractBase):
    pass


class ContractUpdate(SchemaModel):
    tenant_id: int | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: ContractStatus | None = None
    monthly_rent: MoneyAmount | None = None
    deposit_amount: MoneyAmount | None = None
    electricity_unit_price: MoneyAmount | None = None
    water_unit_price: MoneyAmount | None = None
    note: str | None = None

    @model_validator(mode="after")
    def validate_date_range(self) -> "ContractUpdate":
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date < self.start_date
        ):
            raise ValueError("end_date must be greater than or equal to start_date")
        return self


class ContractRead(TimestampedReadModel):
    room_id: int
    tenant_id: int
    tenant_name: str
    tenant_phone: str | None
    tenant_email: EmailStr | None
    start_date: date
    end_date: date | None
    status: ContractStatus
    monthly_rent: MoneyAmount
    deposit_amount: MoneyAmount
    electricity_unit_price: MoneyAmount
    water_unit_price: MoneyAmount
    note: str | None
