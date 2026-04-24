
from fastapi import APIRouter

from app.api.routes.auth import router as auth_router
from app.api.routes.contract import router as contract_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.health import router as health_router
from app.api.routes.invoice import router as invoice_router
from app.api.routes.maintenance_note import router as maintenance_note_router
from app.api.routes.meter_reading import router as meter_reading_router
from app.api.routes.room import router as room_router
from app.api.routes.user import router as user_router

api_router = APIRouter()
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(dashboard_router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(health_router, prefix="/health", tags=["health"])
api_router.include_router(room_router, prefix="/rooms", tags=["rooms"])
api_router.include_router(contract_router, prefix="/contracts", tags=["contracts"])
api_router.include_router(
    meter_reading_router,
    prefix="/meter-readings",
    tags=["meter-readings"],
)
api_router.include_router(invoice_router, prefix="/invoices", tags=["invoices"])
api_router.include_router(
    maintenance_note_router,
    prefix="/maintenance-notes",
    tags=["maintenance-notes"],
)
api_router.include_router(user_router, prefix="/users", tags=["users"])
