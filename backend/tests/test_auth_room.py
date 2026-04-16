from app.models.enums import UserRole


def test_register_duplicate_email_returns_409_and_forces_owner_role(client):
    payload = {
        "full_name": "Owner One",
        "email": "owner@example.com",
        "phone": "0123456789",
        "password": "secret123",
    }

    first_response = client.post("/api/v1/auth/register", json=payload)

    assert first_response.status_code == 201
    assert first_response.json()["role"] == UserRole.OWNER.value

    second_response = client.post("/api/v1/auth/register", json=payload)

    assert second_response.status_code == 409
    assert second_response.json() == {"detail": "Email is already registered."}


def test_register_rejects_role_assignment_from_client(client):
    payload = {
        "full_name": "Owner One",
        "email": "owner-role@example.com",
        "phone": "0123456789",
        "password": "secret123",
        "role": "tenant",
    }

    response = client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "role"]


def test_duplicate_room_name_returns_409(client, create_user, auth_headers):
    create_user(email="owner@example.com")
    headers = auth_headers("owner@example.com")
    payload = {
        "name": "A101",
        "description": "Front room",
        "area_sqm": "18.50",
        "default_monthly_rent": "3200000.00",
        "default_electricity_unit_price": "3500.00",
        "default_water_unit_price": "15000.00",
        "is_active": True,
    }

    first_response = client.post("/api/v1/rooms", json=payload, headers=headers)
    second_response = client.post("/api/v1/rooms", json=payload, headers=headers)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json() == {"detail": "Room name already exists."}


def test_owner_cannot_access_another_owners_room(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner_a = create_user(email="owner-a@example.com")
    owner_b = create_user(email="owner-b@example.com")
    room = create_room(owner_id=owner_a.id, name="B201")

    response = client.get(
        f"/api/v1/rooms/{room.id}",
        headers=auth_headers(owner_b.email),
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Room not found."}


def test_tenant_cannot_access_owner_only_room_endpoints(client, create_user, auth_headers):
    create_user(email="tenant@example.com", role=UserRole.TENANT)

    response = client.get("/api/v1/rooms", headers=auth_headers("tenant@example.com"))

    assert response.status_code == 403
    assert response.json() == {"detail": "Not enough permissions."}


def test_delete_room_with_related_records_returns_409(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="C301")
    create_contract(room_id=room.id)

    response = client.delete(
        f"/api/v1/rooms/{room.id}",
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Room cannot be deleted because it has related records."
    }
