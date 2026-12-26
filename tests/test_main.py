from sqlalchemy.exc import SQLAlchemyError

from main import app, get_session


VALID_LEAD = {
    "name": "Ada Lovelace",
    "email": "ada@example.com",
    "service_requested": "Website development",
    "budget": 2500,
}


def test_root_returns_api_information(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"
    assert response.json()["docs"] == "/docs"


def test_health_check_confirms_database_connection(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "database": "connected"}


def test_health_check_reports_database_failure(client):
    class BrokenSession:
        def exec(self, statement):
            raise SQLAlchemyError("internal database details")

    def broken_session():
        yield BrokenSession()

    app.dependency_overrides[get_session] = broken_session
    try:
        response = client.get("/health")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}


def test_create_lead_persists_valid_payload(client):
    response = client.post("/leads", json=VALID_LEAD)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] is not None
    assert body["name"] == VALID_LEAD["name"]
    assert body["email"] == VALID_LEAD["email"]


def test_create_lead_rejects_invalid_email(client):
    payload = {**VALID_LEAD, "email": "not-an-email"}

    response = client.post("/leads", json=payload)

    assert response.status_code == 422


def test_create_lead_rejects_negative_budget(client):
    payload = {**VALID_LEAD, "budget": -1}

    response = client.post("/leads", json=payload)

    assert response.status_code == 422


def test_create_lead_rejects_short_name(client):
    payload = {**VALID_LEAD, "name": "A"}

    response = client.post("/leads", json=payload)

    assert response.status_code == 422


def test_list_leads_supports_offset_and_limit(client):
    created_ids = []
    for index in range(3):
        payload = {**VALID_LEAD, "email": f"person{index}@example.com"}
        response = client.post("/leads", json=payload)
        assert response.status_code == 201
        created_ids.append(response.json()["id"])

    response = client.get("/leads?offset=1&limit=1")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == created_ids[1]


def test_list_leads_rejects_limit_above_100(client):
    response = client.get("/leads?limit=101")

    assert response.status_code == 422


def test_get_missing_lead_returns_404(client):
    response = client.get("/leads/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Lead not found"


def test_update_lead_changes_only_submitted_fields(client):
    created = client.post("/leads", json=VALID_LEAD).json()

    response = client.patch(
        f"/leads/{created['id']}",
        json={"service_requested": "API integration"},
    )

    assert response.status_code == 200
    assert response.json()["service_requested"] == "API integration"
    assert response.json()["name"] == VALID_LEAD["name"]


def test_update_lead_rejects_empty_patch(client):
    created = client.post("/leads", json=VALID_LEAD).json()

    response = client.patch(f"/leads/{created['id']}", json={})

    assert response.status_code == 422
    assert response.json()["detail"] == "Provide at least one field to update"


def test_update_lead_rejects_invalid_email(client):
    created = client.post("/leads", json=VALID_LEAD).json()

    response = client.patch(
        f"/leads/{created['id']}",
        json={"email": "bad-email"},
    )

    assert response.status_code == 422


def test_delete_lead_and_confirm_missing_record(client):
    created = client.post("/leads", json=VALID_LEAD).json()
    lead_id = created["id"]

    deleted = client.delete(f"/leads/{lead_id}")
    missing = client.get(f"/leads/{lead_id}")

    assert deleted.status_code == 200
    assert deleted.json()["lead"]["id"] == lead_id
    assert missing.status_code == 404
