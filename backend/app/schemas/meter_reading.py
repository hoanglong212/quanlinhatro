from typing import Annotated

from pydantic import Field, model_validator

from app.schemas.common import MeterValue, SchemaModel, TimestampedReadModel

MeterMonth = Annotated[
    str,
    Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
]


class MeterReadingBase(SchemaModel):
    room_id: int
    month: MeterMonth
    previous_electric: MeterValue | None = None
    current_electric: MeterValue
    previous_water: MeterValue | None = None
    current_water: MeterValue
    note: str | None = None

    @model_validator(mode="after")
    def validate_reading_values(self) -> "MeterReadingBase":
        if (
            self.previous_electric is not None
            and self.current_electric < self.previous_electric
        ):
            raise ValueError("current_electric must be greater than or equal to previous_electric")
        if self.previous_water is not None and self.current_water < self.previous_water:
            raise ValueError("current_water must be greater than or equal to previous_water")
        return self


class MeterReadingCreate(MeterReadingBase):
    pass


class MeterReadingUpdate(SchemaModel):
    month: MeterMonth | None = None
    previous_electric: MeterValue | None = None
    current_electric: MeterValue | None = None
    previous_water: MeterValue | None = None
    current_water: MeterValue | None = None
    note: str | None = None


class MeterReadingRead(TimestampedReadModel):
    room_id: int
    month: str
    previous_electric: MeterValue
    current_electric: MeterValue
    previous_water: MeterValue
    current_water: MeterValue
    note: str | None
