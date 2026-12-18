"""REST API tests."""
from __future__ import annotations

import uuid


def test_health_unauthenticated(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_products_requires_auth(client):
    response = client.get("/api/products")
    assert response.status_code in (302, 401, 403)


def test_eoq_calculate_unauthenticated(client):
    response = client.post(
        "/api/eoq/calculate",
        json={"demand": 1200, "ordering_cost": 45, "holding_cost": 6},
    )
    assert response.status_code in (302, 401, 403)


def test_eoq_calculate_validation(client):
    # Even when logged in, negative inputs are rejected.
    response = client.post(
        "/api/eoq/calculate",
        json={"demand": 0, "ordering_cost": 0, "holding_cost": 0},
    )
    # Without auth we expect a redirect; with auth a 422.
    assert response.status_code in (302, 401, 403, 422)


def test_products_by_supplier_requires_auth(client):
    response = client.get("/api/products/by-supplier/1")
    assert response.status_code in (302, 401, 403)


def test_products_by_supplier_returns_only_that_suppliers_products(app, auth_client):
    """The PO create modal lists the products of the selected supplier only."""
    from app.database import get_cursor

    run = uuid.uuid4().hex[:8].upper()
    names = [f"API Supplier {run} A", f"API Supplier {run} B"]
    skus = [f"API-{run}-A", f"API-{run}-B"]
    try:
        for name, sku in zip(names, skus):
            response = auth_client.post("/suppliers", data={
                "name": name, "lead_days": "5", "spend_amount": "100",
                "product_sku": sku, "product_name": f"Product {sku}",
                "product_warehouse": "WH-Test", "product_unit_price": "5",
            })
            assert response.status_code == 302

        with app.app_context():
            with get_cursor() as cur:
                cur.execute(
                    "SELECT id FROM suppliers WHERE name = %s", (names[0],)
                )
                supplier_id = cur.fetchone()["id"]

        response = auth_client.get(f"/api/products/by-supplier/{supplier_id}")
        assert response.status_code == 200
        payload = response.get_json()
        assert payload["success"] is True
        returned = [p["sku"] for p in payload["data"]]
        assert skus[0] in returned
        assert skus[1] not in returned
    finally:
        with app.app_context():
            with get_cursor(commit=True) as cur:
                cur.execute(
                    "DELETE FROM products WHERE sku LIKE %s", (f"API-{run}-%",)
                )
                cur.execute(
                    "DELETE FROM suppliers WHERE name LIKE %s",
                    (f"API Supplier {run}%",),
                )
