from fastapi.testclient import TestClient
from sqlalchemy import select

from app.models.user import User


def _make_admin(client: TestClient):
    from tests.conftest import TestingSession
    db = TestingSession()
    user = db.execute(select(User)).scalar_one()
    user.is_admin = True
    db.commit()
    db.close()


def _seed_product(client: TestClient, auth_headers: dict) -> int:
    _make_admin(client)
    res = client.post("/api/products", json={
        "name": "笔记本电脑", "price": "5999.00", "stock": 5,
        "description": "高性能笔记本", "category": "电脑", "image_url": "",
    }, headers=auth_headers)
    return res.json()["id"]


def test_create_order_from_cart(client: TestClient, auth_headers: dict):
    product_id = _seed_product(client, auth_headers)

    client.post("/api/cart/items", json={"product_id": product_id, "quantity": 2}, headers=auth_headers)

    res = client.post("/api/orders", headers=auth_headers)
    assert res.status_code == 201
    order = res.json()
    assert order["status"] == "pending"
    assert float(order["total_amount"]) == 5999.00 * 2


def test_create_order_empty_cart(client: TestClient, auth_headers: dict):
    res = client.post("/api/orders", headers=auth_headers)
    assert res.status_code == 400


def test_order_not_found(client: TestClient, auth_headers: dict):
    res = client.get("/api/orders/9999", headers=auth_headers)
    assert res.status_code == 404


def test_order_status_transition(client: TestClient, auth_headers: dict):
    product_id = _seed_product(client, auth_headers)
    client.post("/api/cart/items", json={"product_id": product_id, "quantity": 1}, headers=auth_headers)
    order = client.post("/api/orders", headers=auth_headers).json()

    res = client.put(f"/api/orders/{order['id']}/status", json={"status": "paid"}, headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["status"] == "paid"

    res = client.put(f"/api/orders/{order['id']}/status", json={"status": "pending"}, headers=auth_headers)
    assert res.status_code == 400
