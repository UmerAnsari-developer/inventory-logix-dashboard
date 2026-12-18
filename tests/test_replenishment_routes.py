"""Batch 3 replenishment route contracts (test DB only).

Pins the defects found in the first implementation pass: CSV export returning
HTML, missing template context, paginated totals disagreeing with the rows,
AJAX POST returning a redirect, unpersisted notes, and the missing detail page.
"""
from __future__ import annotations

import pytest

from app.database import get_cursor
from app.repositories import ProductRepository
from app.services import ReplenishmentService
from tests.test_frontend_mitigations import _session_client


def _first_product_id(app) -> int | None:
    with app.app_context():
        with get_cursor() as cur:
            cur.execute(
                "SELECT id FROM products WHERE deleted_at IS NULL ORDER BY id LIMIT 1"
            )
            row = cur.fetchone()
        return row["id"] if row else None


def _draft_product_id(app) -> int | None:
    """Product with a supplier and no existing draft PO (cleans stale drafts)."""
    with app.app_context():
        with get_cursor() as cur:
            cur.execute(
                """
                SELECT p.id
                FROM products p
                WHERE p.deleted_at IS NULL
                  AND p.supplier_id IS NOT NULL
                  AND NOT EXISTS (
                      SELECT 1 FROM purchase_orders po
                      WHERE po.product_id = p.id
                        AND po.status = 'draft'
                        AND po.deleted_at IS NULL
                  )
                ORDER BY p.id
                LIMIT 1
                """
            )
            row = cur.fetchone()
        if row:
            with get_cursor(commit=True) as cur:
                cur.execute(
                    "DELETE FROM purchase_orders WHERE product_id = %s "
                    "AND status = 'draft' AND deleted_at IS NULL",
                    (row["id"],),
                )
        return row["id"] if row else None


def _delete_po(app, po_id: int) -> None:
    with app.app_context():
        with get_cursor(commit=True) as cur:
            cur.execute("DELETE FROM purchase_orders WHERE id = %s", (po_id,))


def test_candidate_total_matches_rows(app):
    """The SQL predicate matches the Python deficit check."""
    with app.app_context():
        products, total = ProductRepository.get_reorder_candidates(limit=10000)
    assert total == len(products)
    assert all("days_cover" in p for p in products)


def test_alerts_page_renders_full_context(app):
    resp = _session_client(app, "admin").get("/replenishment/alerts")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Reorder Alerts" in html
    # Report-style multi-select filters (button + hidden JSON input per filter).
    assert 'id="warehouseButton"' in html
    assert 'id="warehouseJson"' in html
    assert 'id="categoryButton"' in html
    assert 'id="categoryJson"' in html
    assert "Days Cover" in html


def test_alerts_csv_export_is_csv_not_html(app):
    resp = _session_client(app, "admin").get("/replenishment/alerts?format=csv")
    assert resp.status_code == 200
    assert resp.mimetype == "text/csv"
    assert "attachment" in resp.headers["Content-Disposition"]
    text = resp.get_data(as_text=True)
    assert text.splitlines()[0].startswith("SKU,Name")
    assert "Days Cover" in text.splitlines()[0]
    assert "<html" not in text.lower()


def test_alerts_data_total_matches_service_total(app):
    resp = _session_client(app, "admin").get("/replenishment/alerts/data?per_page=100")
    assert resp.status_code == 200
    body = resp.get_json()
    with app.app_context():
        _, total = ReplenishmentService.get_reorder_candidates(limit=1)
    assert body["success"] is True
    assert body["meta"]["total"] == total
    assert body["meta"]["total_pages"] == max(1, (total + 99) // 100)


def test_dashboard_renders(app):
    resp = _session_client(app, "admin").get("/replenishment/dashboard")
    assert resp.status_code == 200
    assert "Replenishment Dashboard" in resp.get_data(as_text=True)


def test_product_detail_renders(app):
    product_id = _first_product_id(app)
    if product_id is None:
        pytest.skip("no products in test DB")

    resp = _session_client(app, "admin").get(
        f"/replenishment/product/{product_id}"
    )
    assert resp.status_code == 200
    assert "Reorder Point" in resp.get_data(as_text=True)


def test_product_detail_404_for_unknown_product(app):
    resp = _session_client(app, "admin").get("/replenishment/product/999999")
    assert resp.status_code == 404


def test_create_draft_po_ajax_returns_json_and_persists_notes(app):
    product_id = _draft_product_id(app)
    if product_id is None:
        pytest.skip("no product with supplier available")

    resp = _session_client(app, "admin").post(
        "/replenishment/draft-po",
        data={"product_id": product_id, "quantity": 5, "notes": "route test notes"},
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
                    "SELECT status, quantity FROM purchase_orders WHERE id = %s",
                    (po_id,),
                )
                po = cur.fetchone()
                assert po["status"] == "draft"
                assert po["quantity"] == 5

                cur.execute(
                    "SELECT detail FROM audit_log "
                    "WHERE action = 'user.replenishment_draft_po' AND target_id = %s "
                    "ORDER BY id DESC LIMIT 1",
                    (po_id,),
                )
                audit = cur.fetchone()
                assert audit["detail"]["notes"] == "route test notes"
    finally:
        _delete_po(app, po_id)


def test_duplicate_draft_po_ajax_returns_400(app):
    product_id = _draft_product_id(app)
    if product_id is None:
        pytest.skip("no product with supplier available")

    client = _session_client(app, "admin")
    first = client.post(
        "/replenishment/draft-po",
        data={"product_id": product_id, "quantity": 5},
        headers={"X-Requested-With": "XMLHttpRequest"},
    )
    assert first.status_code == 200
    po_id = first.get_json()["data"]["po_id"]

    try:
        second = client.post(
            "/replenishment/draft-po",
            data={"product_id": product_id, "quantity": 5},
            headers={"X-Requested-With": "XMLHttpRequest"},
        )
        assert second.status_code == 400
        body = second.get_json()
        assert body["success"] is False
        assert "already exists" in body["error"]["message"]
    finally:
        _delete_po(app, po_id)


def test_non_ajax_post_redirects(app):
    """The plain form path keeps the flash + redirect contract."""
    product_id = _draft_product_id(app)
    if product_id is None:
        pytest.skip("no product with supplier available")

    resp = _session_client(app, "admin").post(
        "/replenishment/draft-po",
        data={"product_id": product_id, "quantity": 5},
    )
    assert resp.status_code == 302

    with app.app_context():
        with get_cursor() as cur:
            cur.execute(
                "SELECT id FROM purchase_orders WHERE product_id = %s "
                "AND status = 'draft' AND deleted_at IS NULL",
                (product_id,),
            )
            row = cur.fetchone()
    if row:
        _delete_po(app, row["id"])
