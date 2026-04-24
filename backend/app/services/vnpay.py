import hashlib
import hmac
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Mapping
from urllib.parse import urlencode

from app.core.config import settings

VN_TIMEZONE = timezone(timedelta(hours=7))
VNPAY_VERSION = "2.1.0"
VNPAY_COMMAND = "pay"
VNPAY_CURRENCY = "VND"
VNPAY_LOCALE = "vn"
VNPAY_ORDER_TYPE = "billpayment"
TXN_REF_PREFIX = "TROLY"
TXN_REF_INVOICE_ID_LENGTH = 10
TXN_REF_PATTERN = re.compile(r"^TROLY(?P<invoice_id>\d{10})\d{14}$")


class VnpayConfigurationError(Exception):
    pass


class VnpaySignatureError(Exception):
    pass


class VnpayTxnRefError(Exception):
    pass


@dataclass(frozen=True)
class VnpayPayment:
    payment_url: str
    qr_payload: str
    amount: Decimal
    invoice_number: str
    expires_at: datetime


@dataclass(frozen=True)
class VnpayReturn:
    invoice_id: int
    amount: Decimal
    response_code: str
    transaction_status: str
    transaction_no: str | None

    @property
    def success(self) -> bool:
        return self.response_code == "00" and self.transaction_status == "00"


def _now_vietnam() -> datetime:
    return datetime.now(VN_TIMEZONE)


def _format_vnpay_datetime(value: datetime) -> str:
    return value.astimezone(VN_TIMEZONE).strftime("%Y%m%d%H%M%S")


def _get_return_url() -> str:
    if settings.VNPAY_RETURN_URL:
        return settings.VNPAY_RETURN_URL

    api_base_url = settings.PUBLIC_API_BASE_URL.rstrip("/")
    return f"{api_base_url}{settings.API_V1_STR}/invoices/vnpay-return"


def _build_txn_ref(invoice_id: int, created_at: datetime) -> str:
    return f"{TXN_REF_PREFIX}{invoice_id:0{TXN_REF_INVOICE_ID_LENGTH}d}{created_at:%Y%m%d%H%M%S}"


def _parse_invoice_id(txn_ref: str) -> int:
    match = TXN_REF_PATTERN.match(txn_ref)
    if match is None:
        raise VnpayTxnRefError

    return int(match.group("invoice_id"))


def _payment_amount(amount: Decimal) -> str:
    return str(int((amount * Decimal("100")).quantize(Decimal("1"))))


def _hash_data(params: Mapping[str, str]) -> str:
    sorted_params = sorted((key, str(value)) for key, value in params.items())
    return urlencode(sorted_params)


def _sign_vnpay_params(params: Mapping[str, str]) -> str:
    if not settings.VNPAY_HASH_SECRET:
        raise VnpayConfigurationError

    data = _hash_data(params)
    return hmac.new(
        settings.VNPAY_HASH_SECRET.encode("utf-8"),
        data.encode("utf-8"),
        hashlib.sha512,
    ).hexdigest()


def create_vnpay_payment(
    *,
    amount: Decimal,
    client_ip: str,
    invoice_id: int,
    invoice_number: str,
) -> VnpayPayment:
    if not settings.VNPAY_TMN_CODE or not settings.VNPAY_HASH_SECRET:
        raise VnpayConfigurationError

    created_at = _now_vietnam()
    expires_at = created_at + timedelta(minutes=settings.VNPAY_PAYMENT_EXPIRE_MINUTES)
    params = {
        "vnp_Amount": _payment_amount(amount),
        "vnp_Command": VNPAY_COMMAND,
        "vnp_CreateDate": _format_vnpay_datetime(created_at),
        "vnp_CurrCode": VNPAY_CURRENCY,
        "vnp_ExpireDate": _format_vnpay_datetime(expires_at),
        "vnp_IpAddr": client_ip,
        "vnp_Locale": VNPAY_LOCALE,
        "vnp_OrderInfo": f"Thanh toan hoa don {invoice_number}",
        "vnp_OrderType": VNPAY_ORDER_TYPE,
        "vnp_ReturnUrl": _get_return_url(),
        "vnp_TmnCode": settings.VNPAY_TMN_CODE,
        "vnp_TxnRef": _build_txn_ref(invoice_id, created_at),
        "vnp_Version": VNPAY_VERSION,
    }
    if settings.VNPAY_BANK_CODE:
        params["vnp_BankCode"] = settings.VNPAY_BANK_CODE

    query_string = _hash_data(params)
    secure_hash = _sign_vnpay_params(params)
    payment_url = f"{settings.VNPAY_PAYMENT_URL}?{query_string}&vnp_SecureHash={secure_hash}"

    return VnpayPayment(
        payment_url=payment_url,
        qr_payload=payment_url,
        amount=amount,
        invoice_number=invoice_number,
        expires_at=expires_at,
    )


def verify_vnpay_return(params: Mapping[str, str]) -> VnpayReturn:
    secure_hash = params.get("vnp_SecureHash")
    if not secure_hash:
        raise VnpaySignatureError

    signed_params = {
        key: value
        for key, value in params.items()
        if key.startswith("vnp_")
        and key not in {"vnp_SecureHash", "vnp_SecureHashType"}
        and value is not None
        and value != ""
    }
    expected_hash = _sign_vnpay_params(signed_params)
    if not hmac.compare_digest(expected_hash.lower(), secure_hash.lower()):
        raise VnpaySignatureError

    txn_ref = signed_params.get("vnp_TxnRef")
    raw_amount = signed_params.get("vnp_Amount")
    if txn_ref is None or raw_amount is None:
        raise VnpayTxnRefError

    return VnpayReturn(
        invoice_id=_parse_invoice_id(txn_ref),
        amount=Decimal(raw_amount) / Decimal("100"),
        response_code=signed_params.get("vnp_ResponseCode", ""),
        transaction_status=signed_params.get("vnp_TransactionStatus", ""),
        transaction_no=signed_params.get("vnp_TransactionNo"),
    )
