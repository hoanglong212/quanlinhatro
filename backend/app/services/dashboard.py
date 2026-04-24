import calendar
from datetime import date
from decimal import Decimal

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.enums import PaymentStatus
from app.models.invoice import Invoice
from app.models.room import Room
from app.models.user import User


def _month_range(month: str) -> tuple[date, date]:
    year, month_number = (int(part) for part in month.split("-"))
    last_day = calendar.monthrange(year, month_number)[1]
    return date(year, month_number, 1), date(year, month_number, last_day)


def _money(value: Decimal | None) -> Decimal:
    return value or Decimal("0.00")


def get_dashboard_summary(db: Session, owner: User, month: str) -> dict[str, object]:
    period_start, period_end = _month_range(month)
    statement = (
        select(
            func.count(Invoice.id).label("total_invoices"),
            func.coalesce(func.sum(Invoice.total_amount), 0).label("total_amount"),
            func.coalesce(
                func.sum(
                    case(
                        (Invoice.payment_status == PaymentStatus.PAID, Invoice.total_amount),
                        else_=0,
                    )
                ),
                0,
            ).label("paid_amount"),
            func.coalesce(
                func.sum(
                    case(
                        (Invoice.payment_status == PaymentStatus.UNPAID, Invoice.total_amount),
                        else_=0,
                    )
                ),
                0,
            ).label("unpaid_amount"),
            func.coalesce(
                func.sum(
                    case(
                        (Invoice.payment_status == PaymentStatus.PENDING_CONFIRMATION, 1),
                        else_=0,
                    )
                ),
                0,
            ).label("pending_count"),
            func.coalesce(
                func.sum(
                    case(
                        (Invoice.payment_status == PaymentStatus.PAID, 1),
                        else_=0,
                    )
                ),
                0,
            ).label("paid_count"),
            func.coalesce(
                func.sum(
                    case(
                        (Invoice.payment_status == PaymentStatus.UNPAID, 1),
                        else_=0,
                    )
                ),
                0,
            ).label("unpaid_count"),
        )
        .join(Invoice.room)
        .where(
            Room.owner_id == owner.id,
            Invoice.period_start == period_start,
            Invoice.period_end == period_end,
        )
    )
    row = db.execute(statement).one()

    return {
        "total_invoices": row.total_invoices,
        "total_amount": _money(row.total_amount),
        "paid_amount": _money(row.paid_amount),
        "unpaid_amount": _money(row.unpaid_amount),
        "pending_count": row.pending_count,
        "paid_count": row.paid_count,
        "unpaid_count": row.unpaid_count,
    }
