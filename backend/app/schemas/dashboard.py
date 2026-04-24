from app.schemas.common import MoneyAmount, SchemaModel


class DashboardSummaryRead(SchemaModel):
    total_invoices: int
    total_amount: MoneyAmount
    paid_amount: MoneyAmount
    unpaid_amount: MoneyAmount
    pending_count: int
    paid_count: int
    unpaid_count: int
