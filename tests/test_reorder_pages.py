"""Reorder / replenishment page contracts (test DB only).

Covers the UI routes behind the reorder-alerts and replenishment-alerts
pages: filter narrowing, CSV export, draft-PO creation, the per-row
"mark ordered" and "auto-draft" actions, and viewer RBAC.

Every test cleans up the rows it creates (purchase orders, products.on_order
and the auto_reorder setting) so the shared test DB stays usable.
"""
from __future__ import annotations

import csv
import io
from urllib.parse import quote_plus

import pytest

from app.database import get_cursor
from app.repositories import ProductRepository, SettingsRepository, UserRepository
from app.utils.cache import cache_bust_settings
from tests.test_frontend_mitigations import _session_client

DRAFT_PO_URL = "/replenishment/draft-po"


# ── helpers ──────────────────────────────────────────────────────────────
def _candidates(app) -> list[dict]:
    with app.app_context():
        products, _ = ProductRepository.get_reorder_candidates(limit=10000)
    return products


def _low_stock_product(app, *, with_supplier: bool) -> dict | None:
    """A low-stock product, with or without a supplier assigned.

    Products that already carry an open draft PO are skipped: the draft-PO
    endpoint refuses a second draft for the same product.
    """
    with app.app_context():
        with get_cursor() as cur:
            cur.execute(
                """
                SELECT id, sku, supplier_id, category, warehouse
                FROM products p
                WHERE deleted_at IS NULL
                  AND current_stock <= reorder_point
                  AND (supplier_id IS NOT NULL) = %s
                  AND NOT EXISTS (
                      SELECT 1 FROM purchase_orders po
                      WHERE po.product_id = p.id
                        AND po.status = 'draft'
                        AND po.deleted_at IS NULL
                  )
                ORDER BY id
                LIMIT 1
                """,
                (with_supplier,),
            )
            row = cur.fetchone()
    return dict(row) if row else None


def _replenishable_product(app) -> dict | None:
    """Low-stock product with a supplier AND EOQ inputs (detail-page form)."""
    with app.app_context():
        with get_cursor() as cur:
            cur.execute(
                """
                SELECT id, sku, supplier_id
                FROM products p
                WHERE deleted_at IS NULL
                  AND current_stock <= reorder_point
                  AND supplier_id IS NOT NULL
                  AND demand_rate > 0 AND ordering_cost > 0 AND holding_cost > 0
                  AND NOT EXISTS (
                      SELECT 1 FROM purchase_orders po
                      WHERE po.product_id = p.id
                        AND po.status = 'draft'
                        AND po.deleted_at IS NULL
                  )
                ORDER BY id
                LIMIT 1
                """
            )
            row = cur.fetchone()
    return dict(row) if row else None


def _admin_id(app) -> int:
    with app.app_context():
        user = UserRepository.find_by_username("admin")
    assert user is not None, "missing admin user in test DB"
    return user["id"]


def _auto_pos(app) -> list[dict]:
    with app.app_context():
        with get_cursor() as cur:
            cur.execute(
                "SELECT id, po_number, product_id, status, quantity "
                "FROM purchase_orders WHERE po_number LIKE 'AUTO-%'"
            )
            return [dict(r) for r in cur.fetchall()]


def _cleanup_auto_pos(app) -> None:
    """Remove AUTO- purchase orders and restore the products they touched."""
    with app.app_context():
        with get_cursor(commit=True) as cur:
            cur.execute(
                "SELECT DISTINCT product_id FROM purchase_orders WHERE po_number LIKE 'AUTO-%'"
            )
            product_ids = [r["product_id"] for r in cur.fetchall()]
            cur.execute("DELETE FROM purchase_orders WHERE po_number LIKE 'AUTO-%'")
            for product_id in product_ids:
                cur.execute(
                    "UPDATE products SET on_order = 0 WHERE id = %s", (product_id,)
                )


def _delete_po(app, po_id: int) -> None:
    with app.app_context():
        with get_cursor(commit=True) as cur:
            cur.execute("DELETE FROM purchase_orders WHERE id = %s", (po_id,))


def _set_auto_reorder(app, user_id: int, value: str) -> None:
    with app.app_context():
        SettingsRepository.set_many(user_id, {"auto_reorder": value})
        cache_bust_settings()


@pytest.fixture()
def clean_po_state(app):
    """No AUTO- POs and no on_order side effects before/after a test."""
    _cleanup_auto_pos(app)
    yield
    _cleanup_auto_pos(app)


# ── filters ──────────────────────────────────────────────────────────────
def test_category_filter_narrows_alerts(app):
    candidates = _candidates(app)
    if len(candidates) < 2:
        pytest.skip("not enough reorder candidates in test DB")

    categories = [p["category"] for p in candidates if p.get("category")]
    if not categories:
        pytest.skip("no categorised reorder candidates")
    category = max(set(categories), key=categories.count)

    baseline = _session_client(app, "admin").get(
        "/replenishment/alerts/data?per_page=100"
    ).get_json()["meta"]["total"]

    body = _session_client(app, "admin").get(
        f"/replenishment/alerts/data?per_page=100&category={quote_plus(category)}"
    ).get_json()

    assert body["success"] is True
    assert 0 < body["meta"]["total"] < baseline
    assert body["data"], "filtered result set is empty"
    assert all(row["category"] == category for row in body["data"])


def test_warehouse_filter_narrows_alerts(app):
    candidates = _candidates(app)
    warehouses = [p["warehouse"] for p in candidates if p.get("warehouse")]
    if not warehouses:
        pytest.skip("no warehouse-scoped reorder candidates")
    warehouse = max(set(warehouses), key=warehouses.count)

    baseline = _session_client(app, "admin").get(
        "/replenishment/alerts/data?per_page=100"
    ).get_json()["meta"]["total"]

    body = _session_client(app, "admin").get(
        f"/replenishment/alerts/data?per_page=100&warehouse={quote_plus(warehouse)}"
    ).get_json()

    assert body["success"] is True
    assert 0 < body["meta"]["total"] <= baseline
    assert all(row["warehouse"] == warehouse for row in body["data"])


def test_status_filter_narrows_alerts(app):
    baseline = _session_client(app, "admin").get(
        "/replenishment/alerts/data?per_page=100"
    ).get_json()["meta"]["total"]
    if baseline < 2:
        pytest.skip("not enough reorder candidates in test DB")

    for status in ("critical", "warning"):
        body = _session_client(app, "admin").get(
            f"/replenishment/alerts/data?per_page=100&status={status}"
        ).get_json()
        assert body["success"] is True
        assert 0 < body["meta"]["total"] < baseline, status
        assert all(row["status"] == status for row in body["data"]), status


def test_invalid_filter_values_do_not_500(app):
    resp = _session_client(app, "admin").get(
        "/replenishment/alerts/data?category=nope&status=nope&page=xyz&per_page=abc"
    )
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["success"] is True
    assert body["meta"]["total"] == 0
    assert body["data"] == []


def test_pagination_links_preserve_filters(app):
    candidates = _candidates(app)
    categories = [p["category"] for p in candidates if p.get("category")]
    if not categories:
        pytest.skip("no categorised reorder candidates")
    category = max(set(categories), key=categories.count)

    resp = _session_client(app, "admin").get(
        f"/replenishment/alerts?per_page=1&category={quote_plus(category)}"
    )
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "page=2" in html, "pagination link missing"
    assert quote_plus(category) in html, "filter value dropped from pagination link"


# ── CSV export ───────────────────────────────────────────────────────────
def test_csv_export_returns_csv_with_rows(app):
    client = _session_client(app, "admin")
    total = client.get("/replenishment/alerts/data?per_page=100").get_json()["meta"]["total"]

    resp = client.get("/replenishment/alerts?format=csv")
    assert resp.status_code == 200
    assert resp.mimetype == "text/csv"
    assert "attachment" in resp.headers.get("Content-Disposition", "")

    lines = resp.get_data(as_text=True).strip().splitlines()
    assert lines[0].startswith("SKU,Name")
    assert "Status" in lines[0]
    assert "<html" not in resp.get_data(as_text=True).lower()
    assert len(lines) - 1 == total, "CSV row count does not match the filtered total"


def test_csv_export_respects_category_filter(app):
    candidates = _candidates(app)
    categories = [p["category"] for p in candidates if p.get("category")]
    if not categories:
        pytest.skip("no categorised reorder candidates")
    category = max(set(categories), key=categories.count)

    resp = _session_client(app, "admin").get(
        f"/replenishment/alerts?format=csv&category={quote_plus(category)}"
    )
    assert resp.status_code == 200
    rows = list(csv.reader(io.StringIO(resp.get_data(as_text=True))))
    assert len(rows) > 1
    for row in rows[1:]:
        assert row[2] == category, row


# ── draft PO creation ────────────────────────────────────────────────────
def test_draft_po_creates_draft_row_for_product(app):
    product = _low_stock_product(app, with_supplier=True)
    if product is None:
        pytest.skip("no low-stock product with supplier in test DB")

    # Payload + headers exactly as _replenishment_po_modal.html sends them.
    resp = _session_client(app, "admin").post(
        DRAFT_PO_URL,
        data={"product_id": product["id"], "quantity": 7, "notes": "reorder page test"},
        headers={"X-Requested-With": "XMLHttpRequest"},
    )
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["success"] is True
    po_id = body["data"]["po_id"]

    try:
        with app.app_context():
            with get_cursor() as cur:
                cur.execute(
                    "SELECT product_id, status, quantity FROM purchase_orders WHERE id = %s",
                    (po_id,),
                )
                po = cur.fetchone()
        assert po["product_id"] == product["id"]
        assert po["status"] == "draft"
        assert po["quantity"] == 7
    finally:
        _delete_po(app, po_id)


def test_detail_page_draft_po_form_targets_working_endpoint(app):
    product = _replenishable_product(app)
    if product is None:
        pytest.skip("no replenishable product with supplier in test DB")

    resp = _session_client(app, "admin").get(f"/replenishment/product/{product['id']}")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert f'action="{DRAFT_PO_URL}"' in html, "detail page form points elsewhere"

    # The form's own target must accept its own payload.
    posted = _session_client(app, "admin").post(
        DRAFT_PO_URL,
        data={"product_id": product["id"], "quantity": 3,
              "notes": "Replenishment order from product detail"},
    )
    assert posted.status_code == 302

    with app.app_context():
        with get_cursor() as cur:
            cur.execute(
                "SELECT id FROM purchase_orders WHERE product_id = %s "
                "AND status = 'draft' AND deleted_at IS NULL",
                (product["id"],),
            )
            row = cur.fetchone()
    assert row is not None, "detail-page form did not create a draft PO"
    _delete_po(app, row["id"])


# ── mark ordered / auto draft ────────────────────────────────────────────
def test_mark_ordered_creates_draft_po(app, clean_po_state):
    product = _low_stock_product(app, with_supplier=True)
    if product is None:
        pytest.skip("no low-stock product with supplier in test DB")

    resp = _session_client(app, "admin").post(
        f"/reorder-alerts/{product['id']}/mark-ordered"
    )
    assert resp.status_code == 302

    pos = [p for p in _auto_pos(app) if p["product_id"] == product["id"]]
    assert len(pos) == 1
    assert pos[0]["status"] == "draft"
    assert pos[0]["po_number"].endswith(product["sku"])


def test_mark_ordered_twice_does_not_500(app, clean_po_state):
    """Same-day repeat hits the UNIQUE po_number constraint — must not 500."""
    product = _low_stock_product(app, with_supplier=True)
    if product is None:
        pytest.skip("no low-stock product with supplier in test DB")

    client = _session_client(app, "admin")
    first = client.post(f"/reorder-alerts/{product['id']}/mark-ordered")
    assert first.status_code == 302

    second = client.post(
        f"/reorder-alerts/{product['id']}/mark-ordered", follow_redirects=True
    )
    assert second.status_code == 200
    assert "already exists" in second.get_data(as_text=True)

    pos = [p for p in _auto_pos(app) if p["product_id"] == product["id"]]
    assert len(pos) == 1, "duplicate purchase order created"


def test_mark_ordered_without_supplier_does_not_500(app, clean_po_state):
    product = _low_stock_product(app, with_supplier=False)
    if product is None:
        pytest.skip("no low-stock product without supplier in test DB")

    resp = _session_client(app, "admin").post(
        f"/reorder-alerts/{product['id']}/mark-ordered", follow_redirects=True
    )
    assert resp.status_code == 200
    assert "no supplier" in resp.get_data(as_text=True).lower()
    assert not [p for p in _auto_pos(app) if p["product_id"] == product["id"]]


def test_auto_draft_creates_pos_only_for_products_with_supplier(app, clean_po_state):
    admin_id = _admin_id(app)
    _set_auto_reorder(app, admin_id, "on")
    try:
        client = _session_client(app, "admin")
        resp = client.post("/reorder-alerts/auto-draft")
        assert resp.status_code == 302

        created = _auto_pos(app)
        assert created, "auto-draft created no purchase orders"
        with app.app_context():
            with get_cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS n FROM purchase_orders po "
                    "JOIN products p ON p.id = po.product_id "
                    "WHERE po.po_number LIKE 'AUTO-%' AND p.supplier_id IS NULL"
                )
                assert cur.fetchone()["n"] == 0, "PO created for a product without supplier"

        # Re-running with the products back on the reorder list must skip the
        # existing po_numbers instead of failing on the UNIQUE constraint.
        with app.app_context():
            with get_cursor(commit=True) as cur:
                cur.execute(
                    "UPDATE products SET on_order = 0 WHERE id IN "
                    "(SELECT product_id FROM purchase_orders WHERE po_number LIKE 'AUTO-%')"
                )
        before = len(_auto_pos(app))
        rerun = client.post("/reorder-alerts/auto-draft", follow_redirects=True)
        assert rerun.status_code == 200
        assert "already exists for today" in rerun.get_data(as_text=True)
        assert len(_auto_pos(app)) == before, "duplicate purchase orders created"
    finally:
        _set_auto_reorder(app, admin_id, "off")


# ── RBAC ─────────────────────────────────────────────────────────────────
def test_viewer_cannot_mark_ordered(app, clean_po_state):
    product = _low_stock_product(app, with_supplier=True)
    if product is None:
        pytest.skip("no low-stock product with supplier in test DB")

    resp = _session_client(app, "viewer").post(
        f"/reorder-alerts/{product['id']}/mark-ordered"
    )
    assert resp.status_code in (403, 302)
    assert not [p for p in _auto_pos(app) if p["product_id"] == product["id"]]


def test_viewer_cannot_auto_draft(app, clean_po_state):
    resp = _session_client(app, "viewer").post("/reorder-alerts/auto-draft")
    assert resp.status_code in (403, 302)
    assert not _auto_pos(app)


def test_viewer_cannot_create_draft_po(app):
    product = _low_stock_product(app, with_supplier=True)
    if product is None:
        pytest.skip("no low-stock product with supplier in test DB")

    resp = _session_client(app, "viewer").post(
        DRAFT_PO_URL,
        data={"product_id": product["id"], "quantity": 5},
        headers={"X-Requested-With": "XMLHttpRequest"},
    )
    assert resp.status_code in (403, 302)

    with app.app_context():
        with get_cursor() as cur:
            cur.execute(
                "SELECT id FROM purchase_orders WHERE product_id = %s AND status = 'draft'",
                (product["id"],),
            )
            assert cur.fetchone() is None
