from fastapi.testclient import TestClient


def test_create_and_filter_expense(client: TestClient) -> None:
    category = client.post(
        "/api/v1/categories",
        json={"name": "Transporte", "color": "#2563EB"},
    ).json()
    payload = {
        "description": "Ônibus para o trabalho",
        "amount": "6.35",
        "type": "expense",
        "occurred_on": "2026-08-25",
        "category_id": category["id"],
    }

    created = client.post("/api/v1/transactions", json=payload)

    assert created.status_code == 201
    assert created.json()["description"] == payload["description"]

    listed = client.get("/api/v1/transactions", params={"type": "expense"})

    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_reject_unknown_category(client: TestClient) -> None:
    response = client.post(
        "/api/v1/transactions",
        json={
            "description": "Combustível",
            "amount": "200.00",
            "type": "expense",
            "occurred_on": "2026-08-25",
            "category_id": 999,
        },
    )

    assert response.status_code == 404

