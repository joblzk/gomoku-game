from fastapi.testclient import TestClient


def _create_product(client: TestClient, auth_headers: dict, **kwargs) -> dict:
    payload = {"name": "测试商品", "price": "99.00", "stock": 10, "description": "", "category": "测试", "image_url": ""}
    payload.update(kwargs)
    res = client.post("/api/products", json=payload, headers=auth_headers)
    return res.json()


def _make_admin(client: TestClient):
    from tests.conftest import TestingSession
    from sqlalchemy import select
    from app.models.user import User
    db = TestingSession()
    user = db.execute(select(User)).scalar_one()
    user.is_admin = True
    db.commit()
    db.close()


def test_get_empty_product_list(client: TestClient):
    res = client.get("/api/products")
    assert res.status_code == 200
    assert res.json()["total"] == 0


def test_create_product_requires_admin(client: TestClient, auth_headers: dict):
    res = client.post("/api/products", json={"name": "x", "price": "10.00"}, headers=auth_headers)
    assert res.status_code == 403


def test_create_and_get_product(client: TestClient, auth_headers: dict):
    _make_admin(client)
    product = _create_product(client, auth_headers, name="手机", price="1999.00")
    assert product["name"] == "手机"

    res = client.get(f"/api/products/{product['id']}")
    assert res.status_code == 200
    assert res.json()["price"] == "1999.00"


def test_get_nonexistent_product(client: TestClient):
    res = client.get("/api/products/9999")
    assert res.status_code == 404
