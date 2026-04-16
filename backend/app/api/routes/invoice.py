from typing import NoReturn

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentOwner, CurrentTenant, DBSession
from app.schemas.invoice import InvoiceGenerateRequest, InvoicePublicRead, InvoiceRead
from app.services.invoice import (
    InvoiceBillableContractNotFoundError,
    InvoiceDuplicateMonthError,
    InvoiceMeterReadingInvalidError,
    InvoiceMeterReadingNotFoundError,
    InvoicePaymentTransitionError,
    InvoiceRoomNotFoundError,
    confirm_invoice_payment,
    generate_invoice,
    get_invoice_detail,
    get_public_invoice,
    list_invoices,
    mark_invoice_paid,
)

router = APIRouter()
HTTP_422_UNPROCESSABLE = 422


def _raise_invoice_generate_error(exc: Exception) -> NoReturn:
    if isinstance(exc, InvoiceRoomNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found.",
        ) from exc

    if isinstance(exc, InvoiceBillableContractNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Billable contract not found for this billing period.",
        ) from exc

    if isinstance(exc, InvoiceMeterReadingNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meter reading not found.",
        ) from exc

    if isinstance(exc, InvoiceMeterReadingInvalidError):
        raise HTTPException(
            status_code=HTTP_422_UNPROCESSABLE,
            detail="Meter reading values are invalid.",
        ) from exc

    if isinstance(exc, InvoiceDuplicateMonthError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Invoice already exists for this room and month.",
        ) from exc

    if isinstance(exc, InvoicePaymentTransitionError):
        raise HTTPException(
            status_code=HTTP_422_UNPROCESSABLE,
            detail="Invalid payment status transition.",
        ) from exc

    raise exc


@router.post("/generate", response_model=InvoiceRead, status_code=status.HTTP_201_CREATED)
def generate_invoice_endpoint(
    payload: InvoiceGenerateRequest,
    db: DBSession,
    current_owner: CurrentOwner,
) -> InvoiceRead:
    try:
        return generate_invoice(db, current_owner, payload)
    except (
        InvoiceRoomNotFoundError,
        InvoiceBillableContractNotFoundError,
        InvoiceMeterReadingNotFoundError,
        InvoiceMeterReadingInvalidError,
        InvoiceDuplicateMonthError,
    ) as exc:
        _raise_invoice_generate_error(exc)


@router.get("", response_model=list[InvoiceRead])
def list_invoices_endpoint(db: DBSession, current_owner: CurrentOwner) -> list[InvoiceRead]:
    return list_invoices(db, current_owner)


@router.post("/{invoice_id}/mark-paid", response_model=InvoiceRead)
def mark_invoice_paid_endpoint(
    invoice_id: int,
    db: DBSession,
    current_tenant: CurrentTenant,
) -> InvoiceRead:
    try:
        invoice = mark_invoice_paid(db, current_tenant, invoice_id)
    except InvoicePaymentTransitionError as exc:
        _raise_invoice_generate_error(exc)

    if invoice is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found.",
        )

    return invoice


@router.post("/{invoice_id}/confirm-payment", response_model=InvoiceRead)
def confirm_invoice_payment_endpoint(
    invoice_id: int,
    db: DBSession,
    current_owner: CurrentOwner,
) -> InvoiceRead:
    try:
        invoice = confirm_invoice_payment(db, current_owner, invoice_id)
    except InvoicePaymentTransitionError as exc:
        _raise_invoice_generate_error(exc)

    if invoice is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found.",
        )

    return invoice


@router.get("/public/{public_token}", response_model=InvoicePublicRead)
def get_public_invoice_endpoint(public_token: str, db: DBSession) -> InvoicePublicRead:
    invoice = get_public_invoice(db, public_token)
    if invoice is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found.",
        )

    return invoice


@router.get("/{invoice_id}", response_model=InvoiceRead)
def get_invoice_detail_endpoint(
    invoice_id: int,
    db: DBSession,
    current_owner: CurrentOwner,
) -> InvoiceRead:
    invoice = get_invoice_detail(db, current_owner, invoice_id)
    if invoice is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found.",
        )

    return invoice
