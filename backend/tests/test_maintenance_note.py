from app.models.enums import UserRole


def _maintenance_note_payload(room_id: int, **overrides):
    payload = {
        "room_id": room_id,
        "note_date": "2026-04-16",
        "title": "Broken air conditioner",
        "amount": "450000.00",
        "items": "Gas refill and cleaning",
        "note": "Tenant reported weak cooling.",
    }
    payload.update(overrides)
    return payload


def test_create_maintenance_note_happy_path(client, create_user, create_room, auth_headers):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="N101")

    response = client.post(
        "/api/v1/maintenance-notes",
        json=_maintenance_note_payload(room.id),
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["room_id"] == room.id
    assert body["room_name"] == room.name
    assert body["note_date"] == "2026-04-16"
    assert body["title"] == "Broken air conditioner"
    assert body["amount"] == "450000.00"


def test_maintenance_note_requires_owned_room(client, create_user, create_room, auth_headers):
    owner_a = create_user(email="owner-a@example.com")
    owner_b = create_user(email="owner-b@example.com")
    room = create_room(owner_id=owner_a.id, name="N201")

    response = client.post(
        "/api/v1/maintenance-notes",
        json=_maintenance_note_payload(room.id),
        headers=auth_headers(owner_b.email),
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Room not found."}


def test_owner_cannot_manage_another_owners_maintenance_note(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner_a = create_user(email="owner-a@example.com")
    owner_b = create_user(email="owner-b@example.com")
    room = create_room(owner_id=owner_a.id, name="N301")
    owner_a_headers = auth_headers(owner_a.email)
    owner_b_headers = auth_headers(owner_b.email)
    create_response = client.post(
        "/api/v1/maintenance-notes",
        json=_maintenance_note_payload(room.id),
        headers=owner_a_headers,
    )
    note_id = create_response.json()["id"]

    list_response = client.get("/api/v1/maintenance-notes", headers=owner_b_headers)
    get_response = client.get(f"/api/v1/maintenance-notes/{note_id}", headers=owner_b_headers)
    update_response = client.put(
        f"/api/v1/maintenance-notes/{note_id}",
        json={"title": "Updated"},
        headers=owner_b_headers,
    )
    delete_response = client.delete(f"/api/v1/maintenance-notes/{note_id}", headers=owner_b_headers)

    assert create_response.status_code == 201
    assert list_response.status_code == 200
    assert list_response.json() == []
    assert get_response.status_code == 404
    assert update_response.status_code == 404
    assert delete_response.status_code == 404


def test_tenant_cannot_access_maintenance_note_endpoints(client, create_user, auth_headers):
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    headers = auth_headers(tenant.email)
    requests = [
        ("post", "/api/v1/maintenance-notes", _maintenance_note_payload(1)),
        ("get", "/api/v1/maintenance-notes", None),
        ("get", "/api/v1/maintenance-notes/1", None),
        ("put", "/api/v1/maintenance-notes/1", {"title": "Updated"}),
        ("delete", "/api/v1/maintenance-notes/1", None),
    ]

    for method, url, json_payload in requests:
        response = client.request(method.upper(), url, json=json_payload, headers=headers)

        assert response.status_code == 403
        assert response.json() == {"detail": "Not enough permissions."}


def test_maintenance_note_update_and_delete(client, create_user, create_room, auth_headers):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="N401")
    headers = auth_headers(owner.email)
    create_response = client.post(
        "/api/v1/maintenance-notes",
        json=_maintenance_note_payload(room.id),
        headers=headers,
    )
    note_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/v1/maintenance-notes/{note_id}",
        json={"title": "Replaced air conditioner capacitor", "amount": "300000.00"},
        headers=headers,
    )
    delete_response = client.delete(f"/api/v1/maintenance-notes/{note_id}", headers=headers)
    get_response = client.get(f"/api/v1/maintenance-notes/{note_id}", headers=headers)

    assert create_response.status_code == 201
    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Replaced air conditioner capacitor"
    assert update_response.json()["amount"] == "300000.00"
    assert delete_response.status_code == 204
    assert get_response.status_code == 404
