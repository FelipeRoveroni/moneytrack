from fastapi.testclient import TestClient


def test_create_and_list_category(client: TestClient) -> None:
    created = client.post(
        "/api/v1/categories",
        json={"name": "Transporte", "color": "#2563EB"},
    )

    assert created.status_code == 201
    assert created.json()["name"] == "Transporte"

    listed = client.get("/api/v1/categories")

    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_reject_duplicate_category(client: TestClient) -> None:
    payload = {"name": "Alimentação", "color": "#16A34A"}

    assert client.post("/api/v1/categories", json=payload).status_code == 201
    duplicate = client.post("/api/v1/categories", json=payload)

    assert duplicate.status_code == 409

