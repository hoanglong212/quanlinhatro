from typing import NoReturn

from fastapi import APIRouter, HTTPException, Response, status

from app.api.deps import CurrentOwner, DBSession
from app.schemas.contract import ContractCreate, ContractRead, ContractUpdate
from app.services.contract import (
    ContractActiveAlreadyExistsError,
    ContractDateRangeError,
    ContractDeleteConflictError,
    ContractInvalidStatusTransitionError,
    ContractRequiredFieldNullError,
    ContractTenantEmailAlreadyExistsError,
    ContractRoomNotFoundError,
    ContractTenantNotFoundError,
    ContractTenantRoleError,
    create_contract,
    delete_contract,
    get_contract_detail,
    list_contracts,
    update_contract,
)

router = APIRouter()
HTTP_422_UNPROCESSABLE = 422


def _raise_contract_create_update_error(exc: Exception) -> NoReturn:
    if isinstance(exc, ContractRoomNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found.",
        ) from exc

    if isinstance(exc, ContractTenantNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found.",
        ) from exc

    if isinstance(exc, ContractTenantRoleError):
        raise HTTPException(
            status_code=HTTP_422_UNPROCESSABLE,
            detail="Tenant user must have tenant role.",
        ) from exc

    if isinstance(exc, ContractTenantEmailAlreadyExistsError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Tenant email already exists.",
        ) from exc

    if isinstance(exc, ContractActiveAlreadyExistsError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Room already has an active contract.",
        ) from exc

    if isinstance(exc, ContractDateRangeError):
        raise HTTPException(
            status_code=HTTP_422_UNPROCESSABLE,
            detail="Contract end date must be greater than or equal to start date.",
        ) from exc

    if isinstance(exc, ContractInvalidStatusTransitionError):
        raise HTTPException(
            status_code=HTTP_422_UNPROCESSABLE,
            detail="Contract status cannot transition back to active.",
        ) from exc

    if isinstance(exc, ContractRequiredFieldNullError):
        raise HTTPException(
            status_code=HTTP_422_UNPROCESSABLE,
            detail=f"{exc.field} cannot be null.",
        ) from exc

    raise exc


@router.post("", response_model=ContractRead, status_code=status.HTTP_201_CREATED)
def create_contract_endpoint(
    payload: ContractCreate,
    db: DBSession,
    current_owner: CurrentOwner,
) -> ContractRead:
    try:
        return create_contract(db, current_owner, payload)
    except (
        ContractRoomNotFoundError,
        ContractTenantNotFoundError,
        ContractTenantRoleError,
        ContractTenantEmailAlreadyExistsError,
        ContractActiveAlreadyExistsError,
        ContractDateRangeError,
    ) as exc:
        _raise_contract_create_update_error(exc)


@router.get("", response_model=list[ContractRead])
def list_contracts_endpoint(db: DBSession, current_owner: CurrentOwner) -> list[ContractRead]:
    return list_contracts(db, current_owner)


@router.get("/{contract_id}", response_model=ContractRead)
def get_contract_detail_endpoint(
    contract_id: int,
    db: DBSession,
    current_owner: CurrentOwner,
) -> ContractRead:
    contract = get_contract_detail(db, current_owner, contract_id)
    if contract is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found.",
        )

    return contract


@router.put("/{contract_id}", response_model=ContractRead)
def update_contract_endpoint(
    contract_id: int,
    payload: ContractUpdate,
    db: DBSession,
    current_owner: CurrentOwner,
) -> ContractRead:
    contract = get_contract_detail(db, current_owner, contract_id)
    if contract is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found.",
        )

    try:
        return update_contract(db, contract, payload)
    except (
        ContractTenantNotFoundError,
        ContractTenantRoleError,
        ContractActiveAlreadyExistsError,
        ContractDateRangeError,
        ContractInvalidStatusTransitionError,
        ContractRequiredFieldNullError,
    ) as exc:
        _raise_contract_create_update_error(exc)


@router.delete("/{contract_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contract_endpoint(
    contract_id: int,
    db: DBSession,
    current_owner: CurrentOwner,
) -> Response:
    contract = get_contract_detail(db, current_owner, contract_id)
    if contract is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found.",
        )

    try:
        delete_contract(db, contract)
    except ContractDeleteConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Contract cannot be deleted because it has related records.",
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)
