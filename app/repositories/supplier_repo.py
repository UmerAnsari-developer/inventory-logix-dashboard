"""Supplier repository via stored procedures."""
from __future__ import annotations

from ..database import get_cursor
from ..utils import format_money_display


class SupplierRepository:
    @staticmethod
    def list_all() -> list[dict]:
        with get_cursor() as cur:
            cur.execute("SELECT * FROM sp_supplier_list_all()")
            rows = list(cur.fetchall())
        for row in rows:
            row["spend_display"] = format_money_display(row.get("spend_amount"))
            row["lead_text"] = f"{row.get('lead_days') or 0} days"
        return rows

    @staticmethod
    def find(supplier_id: int) -> dict | None:
        with get_cursor() as cur:
            cur.execute("SELECT * FROM sp_supplier_find(%s)", (supplier_id,))
            row = cur.fetchone()
        if row:
            row["spend_display"] = format_money_display(row.get("spend_amount"))
            row["lead_text"] = f"{row.get('lead_days') or 0} days"
        return row

    @staticmethod
    def create(payload: dict) -> int:
        initials = "".join([w[0] for w in (payload.get("name") or "").split()[:2]]).upper()[:2]
        with get_cursor(commit=True) as cur:
            cur.execute(
                "SELECT sp_supplier_create(%s,%s,%s,%s,%s,%s,%s)",
                (
                    payload["name"], initials, payload.get("location"),
                    int(payload.get("lead_days") or 0),
                    float(payload.get("spend_amount") or 0),
                    float(payload.get("reliability") or 90.0),
                    payload.get("tone") or "amber",
                ),
            )
            return cur.fetchone()["sp_supplier_create"]

    @staticmethod
    def name_exists(name: str, *, exclude_id: int | None = None) -> bool:
        """True when an active supplier already uses this name (case-insensitive)."""
        with get_cursor() as cur:
            cur.execute(
                "SELECT 1 FROM suppliers WHERE deleted_at IS NULL "
                "AND LOWER(BTRIM(name)) = LOWER(BTRIM(%s)) "
                "AND (%s::int IS NULL OR id <> %s::int) LIMIT 1",
                (name, exclude_id, exclude_id),
            )
            return cur.fetchone() is not None

    @staticmethod
    def create_with_products(supplier_payload: dict, product_payloads: list[dict]) -> int:
        """Insert a supplier and all of its products in ONE transaction.

        Every ``sp_*`` call runs inside the cursor's transaction, so a failure
        on any product rolls the supplier insert back as well — no half-created
        supplier or orphaned products.
        """
        initials = "".join(
            [w[0] for w in (supplier_payload.get("name") or "").split()[:2]]
        ).upper()[:2]
        with get_cursor(commit=True) as cur:
            cur.execute(
                "SELECT sp_supplier_create(%s,%s,%s,%s,%s,%s,%s)",
                (
                    supplier_payload["name"], initials, supplier_payload.get("location"),
                    int(supplier_payload.get("lead_days") or 0),
                    float(supplier_payload.get("spend_amount") or 0),
                    float(supplier_payload.get("reliability") or 90.0),
                    supplier_payload.get("tone") or "amber",
                ),
            )
            supplier_id = cur.fetchone()["sp_supplier_create"]
            for product in product_payloads:
                cur.execute(
                    "SELECT sp_product_create(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (
                        product["sku"], product["name"], product.get("category"),
                        product.get("warehouse") or "WH-Pune",
                        int(product.get("current_stock") or 0),
                        int(product.get("reorder_point") or 0),
                        product.get("demand_rate"), product.get("ordering_cost"),
                        product.get("holding_cost"), product.get("unit_price"),
                        supplier_id,
                    ),
                )
        return supplier_id

    @staticmethod
    def update(supplier_id: int, payload: dict) -> None:
        with get_cursor(commit=True) as cur:
            cur.execute(
                "SELECT sp_supplier_update(%s,%s,%s,%s,%s,%s,%s)",
                (
                    supplier_id,
                    payload["name"], payload.get("location"),
                    int(payload.get("lead_days") or 0),
                    float(payload.get("spend_amount") or 0),
                    float(payload.get("reliability") or 90.0),
                    payload.get("tone") or "amber",
                ),
            )

    @staticmethod
    def delete(supplier_id: int) -> None:
        with get_cursor(commit=True) as cur:
            cur.execute("SELECT sp_supplier_delete(%s)", (supplier_id,))
