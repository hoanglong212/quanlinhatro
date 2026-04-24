from fastapi import APIRouter

from app.api.deps import CurrentOwner, DBSession
from app.schemas.user import TenantOptionRead
from app.services.user import list_tenant_users

router = APIRouter()


@router.get("/tenants", response_model=list[TenantOptionRead])
def list_tenants_endpoint(db: DBSession, _: CurrentOwner) -> list[TenantOptionRead]:
    return list_tenant_users(db)
