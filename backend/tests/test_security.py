"""Unit tests for JWT tokens, secret hashing, and RBAC route enforcement."""

from fastapi.testclient import TestClient

from app.core.security import create_access_token, decode_access_token, hash_secret, verify_secret


def test_jwt_roundtrip_and_secret_verification() -> None:
    token = create_access_token(subject="user-123", role="seller")
    payload = decode_access_token(token)
    assert payload["sub"] == "user-123"
    assert payload["role"] == "seller"

    hashed = hash_secret("482910")
    assert verify_secret("482910", hashed) is True
    assert verify_secret("000000", hashed) is False


def test_rbac_blocks_unauthenticated_and_wrong_role(client: TestClient) -> None:
    # Unauthenticated request rejected with 401
    res_unauth = client.get("/api/v1/analytics/kpis")
    assert res_unauth.status_code == 401

    # Customer cannot access admin-only KPIs -> 403
    customer_token = create_access_token(subject="00000000-0000-0000-0000-000000000001", role="customer")
    res_forbidden = client.get(
        "/api/v1/analytics/kpis",
        headers={"Authorization": f"Bearer {customer_token}"},
    )
    assert res_forbidden.status_code == 403
