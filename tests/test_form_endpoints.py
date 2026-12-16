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
    resp = auth_client.post("/suppliers", data={
        "name": name, "location": "Testville", "lead_days": "7",
        "spend_amount": "1500.00", "reliability": "91", "tone": "green",
    })
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/suppliers")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (name,)
    ) == 1

    # Invalid: required spend_amount missing → flash + redirect, no row.
    bad = f"Form Supplier Bad {RUN}"
    resp = auth_client.post("/suppliers", data={"name": bad, "lead_days": "7"})
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/suppliers")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM suppliers WHERE name = %s", (bad,)
    ) == 0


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

    # Invalid: required name missing → 200 re-render with flash, no row.
    bad_sku = f"FORM-{RUN}-BAD"
    resp = auth_client.post("/products/new", data={
        "sku": bad_sku, "warehouse": "WH-Test", "unit_price": "1",
    })
    assert resp.status_code == 200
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
    assert resp.headers["Location"].endswith("/inventory")
    assert _count(
        app, "SELECT COUNT(*) AS cnt FROM movements WHERE reference = %s", (ref,)
    ) == 1

    # Invalid: quantity 0 → 200 re-render with flash, no row.
    bad_ref = f"FORM-{RUN}-INVALID"
    resp = auth_client.post("/movements/new", data={
        "product_id": str(pid), "type": "IN", "quantity": "0",
        "reference": bad_ref,
    })
    assert resp.status_code == 200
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
