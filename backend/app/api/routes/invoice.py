from typing import NoReturn

from fastapi import APIRouter, HTTPException, Request, status

from app.api.deps import CurrentOwner, CurrentTenant, DBSession
from app.schemas.invoice import (
    InvoiceGenerateRequest,
    InvoicePublicRead,
    InvoiceRead,
    VnpayPaymentRead,
    VnpayReturnRead,
)
from app.services.invoice import (
    InvoiceBillableContractNotFoundError,
    InvoiceDuplicateMonthError,
    InvoiceMeterReadingInvalidError,
    InvoiceMeterReadingNotFoundError,
    InvoicePaymentAmountError,
    InvoicePaymentConfigurationError,
    InvoicePaymentReferenceError,
    InvoicePaymentSignatureError,
    InvoicePaymentTransitionError,
    InvoiceRoomNotFoundError,
    confirm_invoice_payment,
    create_owner_vnpay_payment,
    create_public_vnpay_payment,
    generate_invoice,
    get_invoice_detail,
    get_public_invoice,
    handle_vnpay_return,
    list_invoices,
    mark_invoice_paid,
    mark_public_invoice_paid,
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


def _raise_invoice_payment_error(exc: Exception) -> NoReturn:
    if isinstance(exc, InvoicePaymentConfigurationError):
        raise HTTPException(
            status_code=HTTP_422_UNPROCESSABLE,
            detail="VNPay payment is not configured.",
        ) from exc

    if isinstance(exc, InvoicePaymentAmountError):
        raise HTTPException(
            status_code=HTTP_422_UNPROCESSABLE,
            detail="Invoice amount is invalid for VNPay payment.",
        ) from exc

    if isinstance(exc, InvoicePaymentTransitionError):
        raise HTTPException(
            status_code=HTTP_422_UNPROCESSABLE,
            detail="Invalid payment status transition.",
        ) from exc

    if isinstance(exc, InvoicePaymentSignatureError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid VNPay signature.",
        ) from exc

    if isinstance(exc, InvoicePaymentReferenceError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid VNPay payment reference.",
        ) from exc

    raise exc


def _client_ip(request: Request) -> str:
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",", 1)[0].strip()

    if request.client is None:
        return "127.0.0.1"

    return request.client.host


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


@router.post("/{invoice_id}/vnpay-payment", response_model=VnpayPaymentRead)
def create_owner_vnpay_payment_endpoint(
    invoice_id: int,
    request: Request,
    db: DBSession,
    current_owner: CurrentOwner,
) -> VnpayPaymentRead:
    try:
        payment = create_owner_vnpay_payment(db, current_owner, invoice_id, _client_ip(request))
    except (
        InvoicePaymentAmountError,
        InvoicePaymentConfigurationError,
        InvoicePaymentTransitionError,
    ) as exc:
        _raise_invoice_payment_error(exc)

    if payment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found.",
        )

    return payment


@router.get("/public/{public_token}", response_model=InvoicePublicRead)
def get_public_invoice_endpoint(public_token: str, db: DBSession) -> InvoicePublicRead:
    invoice = get_public_invoice(db, public_token)
    if invoice is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found.",
        )

    return invoice


@router.post("/public/{public_token}/vnpay-payment", response_model=VnpayPaymentRead)
def create_public_vnpay_payment_endpoint(
    public_token: str,
    request: Request,
    db: DBSession,
) -> VnpayPaymentRead:
    try:
        payment = create_public_vnpay_payment(db, public_token, _client_ip(request))
    except (
        InvoicePaymentAmountError,
        InvoicePaymentConfigurationError,
        InvoicePaymentTransitionError,
    ) as exc:
        _raise_invoice_payment_error(exc)

    if payment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found.",
        )

    return payment


@router.post("/public/{public_token}/mark-paid", response_model=InvoicePublicRead)
def mark_public_invoice_paid_endpoint(public_token: str, db: DBSession) -> InvoicePublicRead:
    try:
        invoice = mark_public_invoice_paid(db, public_token)
    except InvoicePaymentTransitionError as exc:
        _raise_invoice_generate_error(exc)

    if invoice is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found.",
        )

    return invoice


@router.get("/vnpay-return", response_model=VnpayReturnRead)
def vnpay_return_endpoint(request: Request, db: DBSession) -> VnpayReturnRead:
    try:
        invoice, result = handle_vnpay_return(db, dict(request.query_params))
    except (
        InvoicePaymentAmountError,
        InvoicePaymentConfigurationError,
        InvoicePaymentReferenceError,
        InvoicePaymentSignatureError,
    ) as exc:
        _raise_invoice_payment_error(exc)

    if invoice is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found.",
        )

    return VnpayReturnRead(
        success=result.success,
        invoice_id=invoice.id,
        payment_status=invoice.payment_status,
        response_code=result.response_code,
        transaction_status=result.transaction_status,
        message="Payment successful." if result.success else "Payment was not completed.",
    )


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
