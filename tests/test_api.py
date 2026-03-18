from fastapi.testclient import TestClient
from app.main import app
import pytest

client = TestClient(app)

def test_health_check():
    """Verify the API is online."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"

def test_create_product():
    """Test creating a product via API."""
    product_data = {
        "name": "Test Laptop",
        "description": "Powerful test machine",
        "price": 1500.0,
        "stock_quantity": 10
    }
    response = client.post("/api/v1/products/", json=product_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == product_data["name"]
    assert "id" in data
    return data["id"]

def test_get_products():
    """Test listing products."""
    response = client.get("/api/v1/products/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_place_order_product_not_found():
    """Test error handling for non-existent product."""
    order_data = {
        "items": [{"product_id": 9999, "quantity": 1}]
    }
    response = client.post("/api/v1/orders/", json=order_data)
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]

def test_place_order_insufficient_stock():
    """Test error handling for out-of-stock items."""
    # 1. Create product with 1 item
    product_data = {
        "name": "Limited Item",
        "price": 10.0,
        "stock_quantity": 1
    }
    p_response = client.post("/api/v1/products/", json=product_data)
    p_id = p_response.json()["id"]

    # 2. Try to buy 2 items
    order_data = {
        "items": [{"product_id": p_id, "quantity": 2}]
    }
    response = client.post("/api/v1/orders/", json=order_data)
    assert response.status_code == 400
    assert "Insufficient stock" in response.json()["detail"]
