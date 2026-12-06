"""Replenishment service — core logic for reorder alerts and draft PO generation."""
from __future__ import annotations

from ..database import get_cursor
from ..repositories import ProductRepository
from ..utils import calculate_eoq
from ..security.audit import AuditRepository


class ReplenishmentService:
    """Service for replenishment planning and draft PO generation."""

    @staticmethod
    def get_reorder_candidates(
        warehouse: str = "",
        category: str = "",
        limit: int = 100,
        offset: int = 0
    ) -> tuple[list[dict], int]:
        """
        Get products needing reorder.
        Returns (products, total_count).
        """
        return ProductRepository.get_reorder_candidates(
            warehouse=warehouse, category=category, limit=limit, offset=offset
        )

    @staticmethod
    def calculate_replenishment_qty(
        product: dict,
        safety_factor: float = 1.0
    ) -> dict | None:
        """
        Calculate suggested replenishment quantity.
        
        Logic:
        1. deficit = max(0, reorder_point - (current_stock + on_order))
        2. If deficit <= 0: return None
        3. Calculate EOQ
        4. suggested_qty = max(EOQ, deficit)
        4. Adjust for safety_factor and supplier lead time
        5. Round to reasonable increment
        
        Returns dict with suggested_qty, eoq, deficit, etc.
        """
        current_stock = product.get("current_stock") or 0
        reorder_point = product.get("reorder_point") or 0
        on_order = product.get("on_order") or 0
        demand = product.get("demand_rate") or 0
        ordering_cost = product.get("ordering_cost") or 0
        holding_cost = product.get("holding_cost") or 0
        supplier_lead_days = product.get("supplier_lead_days") or 0

        deficit = max(0, reorder_point - (current_stock + on_order))

        if deficit <= 0:
            return None

        if demand <= 0 or ordering_cost < 0 or holding_cost <= 0:
            return None

        eoq = calculate_eoq(demand, ordering_cost, holding_cost)
        if not eoq:
            return None

        suggested_qty = max(eoq, deficit)

        # Adjust for safety factor (lead time demand)
        if safety_factor > 1.0 and supplier_lead_days > 0:
            daily_demand = demand / 365.0
            safety_stock = daily_demand * supplier_lead_days * (safety_factor - 1.0)
            suggested_qty = max(suggested_qty, deficit + safety_stock)

        # Round to nearest 1
        suggested_qty = max(1, round(suggested_qty))

        return {
            "suggested_qty": suggested_qty,
            "eoq": round(eoq),
            "deficit": deficit,
            "on_order": product.get("on_order") or 0,
            "current_stock": product.get("current_stock") or 0,
            "reorder_point": product.get("reorder_point") or 0,
            "supplier_lead_days": supplier_lead_days,
            "safety_stock": 0,  # Could be calculated
        }

    @staticmethod
    def create_draft_po_from_replenishment(
        product_id: int,
        quantity: int,
        user_id: int,
        notes: str = "",
    ) -> int:
        """Create a draft PO from a replenishment recommendation.

        The PO insert and its audit row share one transaction. Draft POs do
        not touch ``products.on_order`` — that contract starts at
        draft -> approved (see ``sp_po_create``).
        """
        import uuid
        from datetime import date, timedelta

        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        with get_cursor(commit=True) as cur:
            # Verify product exists and is active
            cur.execute(
                "SELECT id, supplier_id FROM products WHERE id = %s AND deleted_at IS NULL",
                (product_id,)
            )
            product = cur.fetchone()
            if not product:
                raise ValueError(f"Product {product_id} not found or inactive")

            supplier_id = product["supplier_id"]
            if not supplier_id:
                raise ValueError(f"Product {product_id} has no supplier assigned")

            # Check for existing draft PO for this product
            cur.execute(
                "SELECT id FROM purchase_orders WHERE product_id = %s AND status = 'draft' AND deleted_at IS NULL",
                (product_id,)
            )
            existing = cur.fetchone()
            if existing:
                raise ValueError(f"Draft PO already exists for product {product_id}")

            # Get supplier lead_days for ETA
            cur.execute("SELECT lead_days FROM suppliers WHERE id = %s", (supplier_id,))
            supplier = cur.fetchone()
            lead_days = supplier["lead_days"] if supplier and supplier["lead_days"] is not None else 7
            eta_date = date.today() + timedelta(days=lead_days)

            # Generate PO number
            cur.execute("SELECT sp_po_create(%s, %s, %s, %s, %s, %s, %s)",
                (f"REP-{uuid.uuid4().hex[:8].upper()}", supplier_id, product_id,
                 quantity, 0.0, "draft", eta_date))
            po_id = cur.fetchone()["sp_po_create"]

            # Same transaction as the PO: an audit failure rolls the PO back.
            # notes live in the audit detail (purchase_orders has no notes column).
            AuditRepository.record(
                user_id,
                "user.replenishment_draft_po",
                target_type="purchase_order",
                target_id=po_id,
                detail={
                    "product_id": product_id,
                    "quantity": quantity,
                    "notes": notes,
                    "source": "replenishment",
                },
                ip_address=None,
                cur=cur,
            )

            return po_id

    @staticmethod
    def get_replenishment_dashboard_data(
        warehouse: str = "",
        category: str = "",
        limit: int = 100,
        offset: int = 0
    ) -> dict:
        """Dashboard page data with summary stats over the full candidate set."""
        products, total = ReplenishmentService.get_reorder_candidates(
            warehouse, category, limit=10000, offset=0
        )

        # Summary stats apply to every candidate, not just the visible page.
        needing_reorder = len(products)
        critical = len([p for p in products if p["status"] == "critical"])
        total_suggested_value = sum(
            (p["suggested_qty"] or 0) * (p.get("unit_price") or 0)
            for p in products
        )

        return {
            "products": products[offset:offset + limit],
            "total": total,
            "summary": {
                "total_products": total,
                "needing_reorder": needing_reorder,
                "critical": critical,
                "total_suggested_value": round(total_suggested_value, 2)
            }
        }