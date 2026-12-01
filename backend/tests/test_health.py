"""Smoke tests for API health and modular router mounting."""

from fastapi.testclient import TestClient


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "AnnSetu API"}


def test_module_routers_mounted(client: TestClient) -> None:
    prefixes = [
        "auth",
        "users",
        "sellers",
        "listings",
        "orders",
        "payments",
        "inventory",
        "exchange",
        "donations",
        "ml",
        "analytics",
    ]
    for prefix in prefixes:
        res = client.get(f"/api/v1/{prefix}/ping")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"
