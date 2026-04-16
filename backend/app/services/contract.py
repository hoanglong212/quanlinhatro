from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.contract import Contract
from app.models.enums import ContractStatus, UserRole
from app.models.invoice import Invoice
from app.models.meter_reading import MeterReading
from app.models.room import Room
from app.models.user import User
from app.schemas.contract import ContractCreate, ContractUpdate
from app.services.db_errors import (
    is_active_contract_conflict_error,
    is_contract_delete_conflict_error,
)


class ContractRoomNotFoundError(Exception):
    pass


class ContractTenantNotFoundError(Exception):
    pass


class ContractTenantRoleError(Exception):
    pass


class ContractActiveAlreadyExistsError(Exception):
    pass


class ContractDateRangeError(Exception):
    pass


class ContractInvalidStatusTransitionError(Exception):
    pass


class ContractRequiredFieldNullError(Exception):
    def __init__(self, field: str) -> None:
        super().__init__(field)
        self.field = field


class ContractDeleteConflictError(Exception):
    pass


REQUIRED_UPDATE_FIELDS = {
    "tenant_id",
    "start_date",
    "status",
    "monthly_rent",
    "deposit_amount",
    "electricity_unit_price",
    "water_unit_price",
}


def _get_owned_room(db: Session, owner: User, room_id: int) -> Room | None:
    statement = select(Room).where(Room.id == room_id, Room.owner_id == owner.id)
    return db.scalar(statement)


def _get_contract_for_owner(db: Session, owner: User, contract_id: int) -> Contract | None:
    statement = (
        select(Contract)
        .join(Contract.room)
        .where(Contract.id == contract_id, Room.owner_id == owner.id)
    )
    return db.scalar(statement)


def _get_valid_tenant(db: Session, tenant_id: int) -> User:
    tenant = db.get(User, tenant_id)
    if tenant is None:
        raise ContractTenantNotFoundError

    if tenant.role != UserRole.TENANT:
        raise ContractTenantRoleError

    return tenant


def _apply_tenant_snapshot(contract: Contract, tenant: User) -> None:
    contract.tenant_name = tenant.full_name
    contract.tenant_phone = tenant.phone
    contract.tenant_email = tenant.email


def _active_contract_exists(
    db: Session,
    room_id: int,
    *,
    exclude_contract_id: int | None = None,
) -> bool:
    statement = select(Contract.id).where(
        Contract.room_id == room_id,
        Contract.status == ContractStatus.ACTIVE,
    )
    if exclude_contract_id is not None:
        statement = statement.where(Contract.id != exclude_contract_id)

    return db.scalar(statement) is not None


def _validate_date_range(start_date: date, end_date: date | None) -> None:
    if end_date is not None and end_date < start_date:
        raise ContractDateRangeError


def _validate_status_transition(
    current_status: ContractStatus,
    next_status: ContractStatus,
) -> None:
    if current_status != ContractStatus.ACTIVE and next_status == ContractStatus.ACTIVE:
        raise ContractInvalidStatusTransitionError


def _contract_has_dependent_records(db: Session, contract_id: int) -> bool:
    invoice_id = db.scalar(select(Invoice.id).where(Invoice.contract_id == contract_id))
    if invoice_id is not None:
        return True

    meter_reading_id = db.scalar(
        select(MeterReading.id).where(MeterReading.contract_id == contract_id)
    )
    return meter_reading_id is not None


def create_contract(db: Session, owner: User, payload: ContractCreate) -> Contract:
    room = _get_owned_room(db, owner, payload.room_id)
    if room is None:
        raise ContractRoomNotFoundError

    tenant = _get_valid_tenant(db, payload.tenant_id)
    _validate_date_range(payload.start_date, payload.end_date)

    if payload.status == ContractStatus.ACTIVE and _active_contract_exists(db, room.id):
        raise ContractActiveAlreadyExistsError

    contract = Contract(**payload.model_dump())
    _apply_tenant_snapshot(contract, tenant)
    db.add(contract)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_active_contract_conflict_error(exc):
            raise ContractActiveAlreadyExistsError from exc
        raise

    db.refresh(contract)
    return contract


def list_contracts(db: Session, owner: User) -> list[Contract]:
    statement = (
        select(Contract)
        .join(Contract.room)
        .where(Room.owner_id == owner.id)
        .order_by(Contract.created_at.desc(), Contract.id.desc())
    )
    return list(db.scalars(statement).all())


def get_contract_detail(db: Session, owner: User, contract_id: int) -> Contract | None:
    return _get_contract_for_owner(db, owner, contract_id)


def update_contract(db: Session, contract: Contract, payload: ContractUpdate) -> Contract:
    updates = payload.model_dump(exclude_unset=True)
    for field in REQUIRED_UPDATE_FIELDS:
        if field in updates and updates[field] is None:
            raise ContractRequiredFieldNullError(field)

    tenant: User | None = None
    if "tenant_id" in updates:
        tenant = _get_valid_tenant(db, updates["tenant_id"])

    effective_start_date = updates.get("start_date", contract.start_date)
    effective_end_date = updates.get("end_date", contract.end_date)
    _validate_date_range(effective_start_date, effective_end_date)

    effective_status = updates.get("status", contract.status)
    if effective_status == ContractStatus.ACTIVE and _active_contract_exists(
        db,
        contract.room_id,
        exclude_contract_id=contract.id,
    ):
        raise ContractActiveAlreadyExistsError
    if "status" in updates:
        _validate_status_transition(contract.status, effective_status)

    for field, value in updates.items():
        setattr(contract, field, value)

    if tenant is not None:
        _apply_tenant_snapshot(contract, tenant)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_active_contract_conflict_error(exc):
            raise ContractActiveAlreadyExistsError from exc
        raise

    db.refresh(contract)
    return contract


def delete_contract(db: Session, contract: Contract) -> None:
    if _contract_has_dependent_records(db, contract.id):
        raise ContractDeleteConflictError

    db.delete(contract)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_contract_delete_conflict_error(exc):
            raise ContractDeleteConflictError from exc
        raise
