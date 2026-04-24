from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import CurrentOwner, DBSession
from app.schemas.dashboard import DashboardSummaryRead
from app.services.dashboard import get_dashboard_summary

router = APIRouter()

DashboardMonth = Annotated[str, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")]


@router.get("/summary", response_model=DashboardSummaryRead)
def get_dashboard_summary_endpoint(
    month: DashboardMonth,
    db: DBSession,
    current_owner: CurrentOwner,
) -> DashboardSummaryRead:
    return get_dashboard_summary(db, current_owner, month)
