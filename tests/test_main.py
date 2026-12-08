from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["docs"] == "/docs"
    assert data["health"] == "/health"


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_calculate_standard_vat():
    payload = {"unit_price": 1000, "quantity": 2, "vat_rate": 27, "discount_percent": 0}
    response = client.post("/calculate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["net_total"] == 2000.0
    assert data["vat_amount"] == 540.0
    assert data["gross_total"] == 2540.0


def test_calculate_with_discount():
    payload = {"unit_price": 5000, "quantity": 2, "vat_rate": 27, "discount_percent": 10}
    response = client.post("/calculate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["discount_amount"] == 1000.0
    assert data["net_total"] == 9000.0
    assert data["gross_total"] == 11430.0


def test_invalid_unit_price_returns_422():
    payload = {"unit_price": -100, "quantity": 1}
    response = client.post("/calculate", json=payload)
    assert response.status_code == 422