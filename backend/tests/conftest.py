import sys
from datetime import date
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import app.main as main_module
from app.core.security import get_password_hash
from app.db.base import Base
from app.db.session import get_db
from app.main import create_application
from app.models.contract import Contract
from app.models.enums import ContractStatus, UserRole
from app.models.room import Room
from app.models.user import User


@pytest.fixture()
def db_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture()
def db_session_factory(db_engine):
    return sessionmaker(bind=db_engine, autocommit=False, autoflush=False, class_=Session)


@pytest.fixture()
def client(db_engine, db_session_factory):
    def override_get_db():
        db = db_session_factory()
        try:
            yield db
        finally:
            db.close()

    original_engine = main_module.engine
    main_module.engine = db_engine
    app = create_application()
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        main_module.engine = original_engine


@pytest.fixture()
def create_user(db_session_factory):
    def factory(
        *,
        email: str,
        password: str = "secret123",
        role: UserRole = UserRole.OWNER,
        full_name: str = "Test User",
        phone: str | None = "0123456789",
    ) -> User:
        with db_session_factory() as db:
            user = User(
                full_name=full_name,
                email=email,
                phone=phone,
                password_hash=get_password_hash(password),
                role=role,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            db.expunge(user)
            return user

    return factory


@pytest.fixture()
def auth_headers(client):
    def factory(email: str, password: str = "secret123") -> dict[str, str]:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": password},
        )
        assert response.status_code == 200, response.text
        access_token = response.json()["access_token"]
        return {"Authorization": f"Bearer {access_token}"}

    return factory


@pytest.fixture()
def create_room(db_session_factory):
    def factory(*, owner_id: int, name: str = "P101") -> Room:
        with db_session_factory() as db:
            room = Room(
                owner_id=owner_id,
                name=name,
                description="Sample room",
                area_sqm=Decimal("20.00"),
                default_monthly_rent=Decimal("3500000.00"),
                default_electricity_unit_price=Decimal("3500.00"),
                default_water_unit_price=Decimal("15000.00"),
                is_active=True,
            )
            db.add(room)
            db.commit()
            db.refresh(room)
            db.expunge(room)
            return room

    return factory


@pytest.fixture()
def create_contract(db_session_factory):
    def factory(
        *,
        room_id: int,
        tenant_id: int | None = None,
        status: ContractStatus = ContractStatus.ACTIVE,
    ) -> Contract:
        with db_session_factory() as db:
            if tenant_id is not None:
                tenant = db.get(User, tenant_id)
                if tenant is None:
                    raise ValueError("tenant_id does not exist")
            else:
                tenant = User(
                    full_name="Tenant One",
                    email=f"tenant-{uuid4().hex}@example.com",
                    phone="0987654321",
                    password_hash=get_password_hash("secret123"),
                    role=UserRole.TENANT,
                )
                db.add(tenant)
                db.flush()

            contract = Contract(
                room_id=room_id,
                tenant_id=tenant.id,
                tenant_name=tenant.full_name,
                tenant_phone=tenant.phone,
                tenant_email=tenant.email,
                start_date=date(2026, 1, 1),
                end_date=None,
                status=status,
                monthly_rent=Decimal("3500000.00"),
                deposit_amount=Decimal("1000000.00"),
                electricity_unit_price=Decimal("3500.00"),
                water_unit_price=Decimal("15000.00"),
                note=None,
            )
            db.add(contract)
            db.commit()
            db.refresh(contract)
            db.expunge(contract)
            return contract

    return factory
