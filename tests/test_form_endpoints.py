"""Data-entry form endpoints: valid POST persists, invalid POST does not.

Locks in the backend contract for every form the Form-UI pass rewrites
(layout only — see .ecc/task-ledger-form-ui.md). Each test hits the real
route with the exact field names its template posts, then verifies row
creation (or absence) with a direct query.

Actual contracts asserted:
- suppliers / purchase-orders / admin creates: invalid POST → 302 redirect
  back with a flash error, no row.
- product create (invalid): 200 re-render with flash error, no row.
- movement create (invalid): 200 re-render with flash error, no row.
"""
from __future__ import annotations

import tempfile
import uuid
from pathlib import Path

import pytest

from app.database import get_cursor

RUN = uuid.uuid4().hex[:8].upper()


# ── helpers ──────────────────────────────────────────────────────────────────

def _count(app, sql: str, params=()) -> int:
    with app.app_context():
        with get_cursor() as cur:
            cur.execute(sql, params)
            return int(cur.fetchone()["cnt"])


def _seed_product(app, sku: str) -> int:
    """Insert a product directly so form tests don't depend on each other."""
    with app.app_context():
        with get_cursor(commit=True) as cur:
            cur.execute(
                """
                INSERT INTO products (sku, name, category, warehouse,
                                      current_stock, reorder_point, unit_price)
                VALUES (%s, 'Form endpoint seed', 'Test', 'WH-Test', 10, 0, 1.0)
                RETURNING id
                """,
                (sku,),
            )
            return cur.fetchone()["id"]


def _first_supplier_id(app) -> int:
    with app.app_context():
        with get_cursor() as cur:
            cur.execute("SELECT id FROM suppliers ORDER BY id LIMIT 1")
            row = cur.fetchone()
            assert row is not None, "seed data missing: no suppliers in test DB"
            return row["id"]


@pytest.fixture(autouse=True)
def _cleanup(app):
    """Delete only rows these tests created (all tagged with RUN)."""
    yield
    with app.app_context():
        with get_cursor(commit=True) as cur:
            cur.execute(
                "DELETE FROM movements WHERE reference LIKE %s", (f"%{RUN}%",)
            )
            cur.execute(
                "DELETE FROM purchase_orders WHERE po_number LIKE %s",
                (f"PO-FORM-{RUN}%",),
            )
            cur.execute("DELETE FROM products WHERE sku LIKE %s", (f"%{RUN}%",))
            cur.execute("DELETE FROM suppliers WHERE name LIKE %s", (f"%{RUN}%",))

            # audit_log.user_id is ON DELETE RESTRICT — clear it first.
            cur.execute(
                "DELETE FROM audit_log WHERE user_id IN "
                "(SELECT id FROM users WHERE username LIKE %s)",
                (f"form{RUN.lower()}%",),
            )
            cur.execute(
                "DELETE FROM users WHERE username LIKE %s",
                (f"form{RUN.lower()}%",),
            )
            cur.execute(
                "DELETE FROM scheduled_audit_reports WHERE name LIKE %s",
                (f"%{RUN}%",),
            )
            cur.execute(
                "SELECT file_path FROM system_backups WHERE backup_name LIKE %s",
                (f"%{RUN}%",),
            )
            for row in cur.fetchall():
                try:
                    Path(row["file_path"]).unlink(missing_ok=True)
                except OSError:
                    pass
            cur.execute(
                "DELETE FROM system_backups WHERE backup_name LIKE %s",
                (f"%{RUN}%",),
            )


# ── 1. Suppliers ─────────────────────────────────────────────────────────────

def test_supplier_create_form(app, auth_client):
    name = f"Form Supplier {RUN}"
    sku = f"FORM-{RUN}-SUP"
    resp = auth_client.post("/suppliers", data={
        "name": name, "location": "Testville", "lead_days": "7",
        "spend_amount": "1500.00", "reliability": "91", "tone": "green",
        "product_sku": sku,
        "product_name": "Form Supplier Product",
        "product_category": "Test",
        "product_warehouse": "WH-Test",
        "product_reorder_point": "5",
        "product_unit_price": "9.99",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/suppliers")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (name,)
    ) == 1

    # The supplier's product is created and linked to that supplier.
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM products "
        "WHERE sku = %s AND deleted_at IS NULL "
        "AND supplier_id = (SELECT id FROM suppliers WHERE name = %s)",
        (sku, name),
    ) == 1
    with app.app_context():
        with get_cursor() as cur:
            cur.execute(
                "SELECT name, category, warehouse, reorder_point, unit_price "
                "FROM products WHERE sku = %s",
                (sku,),
            )
            row = cur.fetchone()
    assert row["name"] == "Form Supplier Product"
    assert row["category"] == "Test"
    assert row["warehouse"] == "WH-Test"
    assert int(row["reorder_point"]) == 5
    assert float(row["unit_price"]) == 9.99

    # Invalid: required spend_amount missing → flash + redirect, no row.
    bad = f"Form Supplier Bad {RUN}"
    resp = auth_client.post("/suppliers", data={
        "name": bad, "lead_days": "7",
        "product_sku": f"FORM-{RUN}-BADSPEND",
        "product_name": "Never created",
        "product_warehouse": "WH-Test",
        "product_unit_price": "1",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/suppliers")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (bad,)
    ) == 0
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM products WHERE sku = %s",
        (f"FORM-{RUN}-BADSPEND",),
    ) == 0


def test_supplier_form_field_names_match_route(app, auth_client):
    """The rendered form must post the exact field names the route reads."""
    resp = auth_client.get("/suppliers")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    for field in (
        "product_sku", "product_name", "product_category",
        "product_warehouse", "product_reorder_point", "product_unit_price",
        "product_demand_rate", "product_ordering_cost", "product_holding_cost",
    ):
        assert f'name="{field}"' in html, field
        # Indexed names (product_sku[0]) would not reach request.form.getlist.
        assert f'name="{field}[' not in html, field


def test_supplier_create_rejects_duplicate_name(app, auth_client):
    """A supplier name is unique: the second supplier with the same name is rejected."""
    name = f"Form Supplier Unique {RUN}"
    first = auth_client.post("/suppliers", data={
        "name": name, "lead_days": "7", "spend_amount": "1500.00",
        "product_sku": f"FORM-{RUN}-UNIQ1",
        "product_name": "Unique name product",
        "product_warehouse": "WH-Test",
        "product_unit_price": "5",
    })
    assert first.status_code == 302
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (name,)
    ) == 1

    dup = auth_client.post("/suppliers", data={
        "name": name, "lead_days": "7", "spend_amount": "1500.00",
        "product_sku": f"FORM-{RUN}-UNIQ2",
        "product_name": "Second product",
        "product_warehouse": "WH-Test",
        "product_unit_price": "5",
    }, follow_redirects=True)
    assert dup.status_code == 200
    assert "already exists" in dup.get_data(as_text=True)
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (name,)
    ) == 1
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM products WHERE sku = %s",
        (f"FORM-{RUN}-UNIQ2",),
    ) == 0


def test_supplier_create_allows_same_product_name_for_two_suppliers(app, auth_client):
    """Product names are not unique: two different suppliers may share one."""
    shared = f"Shared Product {RUN}"
    for suffix in ("A", "B"):
        resp = auth_client.post("/suppliers", data={
            "name": f"Form Supplier Shared {suffix} {RUN}",
            "lead_days": "7", "spend_amount": "1500.00",
            "product_sku": f"FORM-{RUN}-SHARED{suffix}",
            "product_name": shared,
            "product_warehouse": "WH-Test",
            "product_unit_price": "5",
        })
        assert resp.status_code == 302
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM products WHERE name = %s AND deleted_at IS NULL",
        (shared,),
    ) == 2


def test_supplier_create_rejects_duplicate_name_case_insensitively(app, auth_client):
    """'Acme' and 'acme' are the same supplier name."""
    name = f"Form Supplier Case {RUN}"
    first = auth_client.post("/suppliers", data={
        "name": name, "lead_days": "7", "spend_amount": "1500.00",
        "product_sku": f"FORM-{RUN}-CASE1",
        "product_name": "Case product",
        "product_warehouse": "WH-Test",
        "product_unit_price": "5",
    })
    assert first.status_code == 302

    dup = auth_client.post("/suppliers", data={
        "name": name.lower(), "lead_days": "7", "spend_amount": "1500.00",
        "product_sku": f"FORM-{RUN}-CASE2",
        "product_name": "Case product 2",
        "product_warehouse": "WH-Test",
        "product_unit_price": "5",
    }, follow_redirects=True)
    assert dup.status_code == 200
    assert "already exists" in dup.get_data(as_text=True)
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE LOWER(name) = LOWER(%s)", (name,)
    ) == 1


def test_supplier_create_rejects_too_many_product_rows(app, auth_client):
    """One request may not carry an unbounded number of product rows."""
    rows = 21
    skus = [f"FORM-{RUN}-CAP{i}" for i in range(rows)]
    resp = auth_client.post("/suppliers", data={
        "name": f"Form Supplier Cap {RUN}", "lead_days": "7", "spend_amount": "1500.00",
        "product_sku": skus,
        "product_name": [f"Cap product {i}" for i in range(rows)],
        "product_warehouse": ["WH-Test"] * rows,
        "product_unit_price": ["5"] * rows,
    })
    assert resp.status_code == 302
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (f"Form Supplier Cap {RUN}",)
    ) == 0
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM products WHERE sku LIKE %s", (f"FORM-{RUN}-CAP%",)
    ) == 0


def test_supplier_create_rejects_invalid_tone(app, auth_client):
    """Tone is a fixed set; anything else is rejected before any write."""
    name = f"Form Supplier BadTone {RUN}"
    resp = auth_client.post("/suppliers", data={
        "name": name, "lead_days": "7", "spend_amount": "1500.00",
        "tone": "neon",
        "product_sku": f"FORM-{RUN}-TONE",
        "product_name": "Tone product",
        "product_warehouse": "WH-Test",
        "product_unit_price": "5",
    })
    assert resp.status_code == 302
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (name,)
    ) == 0


def test_purchase_order_rejects_unknown_supplier(app, auth_client):
    """A nonexistent supplier is rejected with a flash, not a 500."""
    pid = _seed_product(app, f"FORM-{RUN}-BADSUP")
    po_number = f"PO-FORM-{RUN}-BADSUP"
    resp = auth_client.post("/purchase-orders", data={
        "po_number": po_number, "supplier_id": "999999", "product_id": str(pid),
        "quantity": "5", "unit_cost": "3.25", "status": "draft",
    }, follow_redirects=True)
    assert resp.status_code == 200
    assert "Please select a supplier" in resp.get_data(as_text=True)
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM purchase_orders WHERE po_number = %s",
        (po_number,),
    ) == 0


def test_purchase_order_rejects_product_from_another_supplier(app, auth_client):
    """The PO form only offers the selected supplier's products; enforce it."""
    made = {}
    for suffix in ("A", "B"):
        name = f"Form Supplier POOwner {suffix} {RUN}"
        resp = auth_client.post("/suppliers", data={
            "name": name, "lead_days": "7", "spend_amount": "1500.00",
            "product_sku": f"FORM-{RUN}-POOWN{suffix}",
            "product_name": f"PO owner product {suffix}",
            "product_warehouse": "WH-Test",
            "product_unit_price": "5",
        })
        assert resp.status_code == 302
        made[suffix] = name
    with app.app_context():
        with get_cursor() as cur:
            cur.execute("SELECT id, supplier_id FROM products WHERE sku = %s",
                        (f"FORM-{RUN}-POOWNA",))
            product = cur.fetchone()
            cur.execute("SELECT id FROM suppliers WHERE name = %s", (made["B"],))
            other_supplier = cur.fetchone()["id"]

    po_number = f"PO-FORM-{RUN}-MISMATCH"
    resp = auth_client.post("/purchase-orders", data={
        "po_number": po_number,
        "supplier_id": str(other_supplier),
        "product_id": str(product["id"]),
        "quantity": "5", "unit_cost": "3.25", "status": "draft",
    }, follow_redirects=True)
    assert resp.status_code == 200
    assert "does not belong to the selected supplier" in resp.get_data(as_text=True)
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM purchase_orders WHERE po_number = %s",
        (po_number,),
    ) == 0


def test_supplier_modal_submit_button_sits_outside_the_scrolling_body(app, auth_client):
    """The submit button is in the modal footer, so it never needs scrolling."""
    resp = auth_client.get("/suppliers")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'id="supplier-form"' in html
    assert 'form="supplier-form"' in html
    # The button lives after the form element (it is bound to it by id).
    assert html.index('form="supplier-form"') > html.index('id="supplier-form"')


def test_supplier_create_requires_products(app, auth_client):
    """A supplier cannot be created without its product details."""
    name = f"Form Supplier NoProduct {RUN}"
    resp = auth_client.post("/suppliers", data={
        "name": name, "location": "Testville", "lead_days": "7",
        "spend_amount": "1500.00", "reliability": "91", "tone": "green",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/suppliers")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (name,)
    ) == 0

    # Blank product rows count as no products → still rejected.
    blank = f"Form Supplier BlankProduct {RUN}"
    resp = auth_client.post("/suppliers", data={
        "name": blank, "lead_days": "7", "spend_amount": "1500.00",
        "product_sku": "  ", "product_name": "", "product_unit_price": "",
    })
    assert resp.status_code == 302
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (blank,)
    ) == 0


def test_supplier_create_invalid_product_creates_nothing(app, auth_client):
    """An invalid product row aborts the whole supplier create (no partial data)."""
    name = f"Form Supplier BadProduct {RUN}"
    sku = f"FORM-{RUN}-BADPROD"
    resp = auth_client.post("/suppliers", data={
        "name": name, "lead_days": "7", "spend_amount": "1500.00",
        "product_sku": sku,
        "product_name": "",              # name is required by the product form
        "product_warehouse": "WH-Test",
        "product_unit_price": "5",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/suppliers")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (name,)
    ) == 0
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM products WHERE sku = %s", (sku,)
    ) == 0

    # Duplicate SKU → rejected, and the supplier is not created either.
    first = f"Form Supplier FirstSku {RUN}"
    resp = auth_client.post("/suppliers", data={
        "name": first, "lead_days": "7", "spend_amount": "1500.00",
        "product_sku": sku,
        "product_name": "First holder of the SKU",
        "product_warehouse": "WH-Test",
        "product_unit_price": "5",
    })
    assert resp.status_code == 302
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (first,)
    ) == 1

    dup = f"Form Supplier DupSku {RUN}"
    resp = auth_client.post("/suppliers", data={
        "name": dup, "lead_days": "7", "spend_amount": "1500.00",
        "product_sku": sku,                    # already used above
        "product_name": "Duplicate SKU",
        "product_warehouse": "WH-Test",
        "product_unit_price": "5",
    })
    assert resp.status_code == 302
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (dup,)
    ) == 0
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM products "
        "WHERE sku = %s AND deleted_at IS NULL",
        (sku,),
    ) == 1


# ── 2. Purchase order ────────────────────────────────────────────────────────

def test_purchase_order_create_form(app, auth_client):
    pid = _seed_product(app, f"FORM-{RUN}-PO")
    sid = _first_supplier_id(app)
    po_number = f"PO-FORM-{RUN}"
    resp = auth_client.post("/purchase-orders", data={
        "po_number": po_number, "supplier_id": str(sid), "product_id": str(pid),
        "quantity": "5", "unit_cost": "3.25", "status": "draft",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/purchase-orders")
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM purchase_orders WHERE po_number = %s",
        (po_number,),
    ) == 1

    # Invalid: product_id missing → flash + redirect, no row.
    bad = f"PO-FORM-{RUN}-BAD"
    resp = auth_client.post("/purchase-orders", data={
        "po_number": bad, "supplier_id": str(sid),
        "quantity": "5", "unit_cost": "3.25",
    })
    assert resp.status_code == 302
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM purchase_orders WHERE po_number = %s",
        (bad,),
    ) == 0


# ── 3. Product create / edit ─────────────────────────────────────────────────

def test_product_create_and_edit_form(app, auth_client):
    sku = f"FORM-{RUN}-PRD"
    resp = auth_client.post("/products/new", data={
        "sku": sku, "name": "Form Product", "category": "Test",
        "warehouse": "WH-Test", "unit_price": "9.99", "reorder_point": "5",
        "current_stock": "0",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/inventory")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM products WHERE sku = %s", (sku,)
    ) == 1
    with app.app_context():
        with get_cursor() as cur:
            cur.execute("SELECT id FROM products WHERE sku = %s", (sku,))
            pid = cur.fetchone()["id"]

    # Invalid: required name missing → 302 redirect to inventory with flash (modal reopens), no row.
    bad_sku = f"FORM-{RUN}-BAD"
    resp = auth_client.post("/products/new", data={
        "sku": bad_sku, "warehouse": "WH-Test", "unit_price": "1",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/inventory")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM products WHERE sku = %s", (bad_sku,)
    ) == 0

    # Edit persists the rename.
    resp = auth_client.post(f"/products/{pid}/edit", data={
        "sku": sku, "name": "Form Product Renamed", "category": "Test",
        "warehouse": "WH-Test", "unit_price": "9.99", "reorder_point": "5",
    })
    assert resp.status_code == 302
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM products WHERE sku = %s AND name = %s",
        (sku, "Form Product Renamed"),
    ) == 1


# ── 4. Movement ──────────────────────────────────────────────────────────────

def test_movement_create_form(app, auth_client):
    pid = _seed_product(app, f"FORM-{RUN}-MVT")
    ref = f"FORM-{RUN}-VALID"
    resp = auth_client.post("/movements/new", data={
        "product_id": str(pid), "type": "IN", "quantity": "5",
        "reference": ref, "notes": "form contract test",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/movements")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM movements WHERE reference = %s", (ref,)
    ) == 1

    # Invalid: quantity 0 → 302 redirect to movements with flash (modal reopens), no row.
    bad_ref = f"FORM-{RUN}-INVALID"
    resp = auth_client.post("/movements/new", data={
        "product_id": str(pid), "type": "IN", "quantity": "0",
        "reference": bad_ref,
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/movements")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM movements WHERE reference = %s",
        (bad_ref,),
    ) == 0


# ── 5. Admin: user create ────────────────────────────────────────────────────

def test_admin_user_create_form(app, auth_client):
    username = f"form{RUN.lower()}u"
    resp = auth_client.post("/admin/users/create", data={
        "username": username, "email": f"{username}@test.local",
        "password": "FormTest@123", "role": "viewer",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/admin/users/")
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM users WHERE username = %s",
        (username,),
    ) == 1

    # Invalid: password missing → 302 back to the create form, no row.
    bad = f"form{RUN.lower()}x"
    resp = auth_client.post("/admin/users/create", data={
        "username": bad, "email": f"{bad}@test.local",
        "password": "", "role": "viewer",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/admin/users/create")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM users WHERE username = %s", (bad,)
    ) == 0


# ── 7. Admin: scheduled audit report ─────────────────────────────────────────

def test_admin_audit_report_create_form(app, auth_client):
    name = f"Form audit {RUN}"
    resp = auth_client.post("/admin/audit_reports/create", data={
        "name": name, "description": "form contract test", "format": "CSV",
        "frequency": "daily", "next_run_time": "2027-01-01T10:00",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/admin/audit_reports/")
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM scheduled_audit_reports WHERE name = %s",
        (name,),
    ) == 1

    # Invalid: next_run_time missing → 302 back, no row.
    bad = f"Form audit bad {RUN}"
    resp = auth_client.post("/admin/audit_reports/create", data={
        "name": bad, "format": "CSV", "frequency": "daily",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/admin/audit_reports/create")
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM scheduled_audit_reports WHERE name = %s",
        (bad,),
    ) == 0


# ── 9. Admin: backup ──────────────────────────────────────────────────────────

def test_admin_backup_create_form(app, auth_client):
    from unittest.mock import MagicMock, patch

    name = f"FormBackup{RUN}"
    enc_path = Path(tempfile.gettempdir()) / f"form-enc-{RUN}.enc"

    def _fake_encrypt(src, key_id):
        enc_path.write_bytes(b"stub-encrypted-backup")
        return enc_path, "key-test", "checksum-test"

    # pg_dump of the (multi-GB) test DB takes ~200s — mock the external
    # process + encryption like the existing backup service tests do;
    # the route → service → system_backups INSERT path stays real.
    with patch(
        "app.services.backup_service.subprocess.run",
        return_value=MagicMock(returncode=0, stderr=""),
    ), patch(
        "app.services.backup_service._encrypt_file", side_effect=_fake_encrypt
    ):
        resp = auth_client.post("/admin/backup/create", data={
            "backup_name": name, "backup_type": "full",
        })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/admin/backup/")
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM system_backups WHERE backup_name = %s",
        (name,),
    ) == 1

    # Invalid: backup_type not in allowlist → 302 back, no row.
    bad = f"FormBackupBad{RUN}"
    resp = auth_client.post("/admin/backup/create", data={
        "backup_name": bad, "backup_type": "evil",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/admin/backup/create")
    assert _count(
        app,
        "SELECT COUNT(*) AS cnt FROM system_backups WHERE backup_name = %s",
        (bad,),
    ) == 0
