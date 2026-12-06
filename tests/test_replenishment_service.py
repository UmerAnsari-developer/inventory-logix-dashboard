"""
Unit tests for ReplenishmentService.
Tests business logic in isolation (mocked dependencies).
"""

import pytest
from unittest.mock import patch

from app.database import get_cursor
from app.services.replenishment_service import ReplenishmentService
from app.utils import days_of_cover


class TestGetReorderCandidates:
    """Tests for get_reorder_candidates method."""

    @pytest.fixture
    def mock_product_repo(self):
        with patch('app.services.replenishment_service.ProductRepository') as mock:
            yield mock

    def test_get_reorder_candidates_basic(self, app, mock_product_repo):
        """Basic filtering returns products needing reorder."""
        # Arrange
        mock_products = [
            {"id": 1, "sku": "SKU-001", "name": "Product A", "current_stock": 5,
             "reorder_point": 20, "on_order": 0, "demand_rate": 100,
             "ordering_cost": 50, "holding_cost": 2, "lead_days": 7,
             "supplier_id": 1, "supplier_name": "Supplier A"},
            {"id": 2, "sku": "SKU-002", "name": "Product B", "current_stock": 15,
             "reorder_point": 10, "on_order": 5, "demand_rate": 200,
             "ordering_cost": 30, "holding_cost": 1, "lead_days": 14,
             "supplier_id": 2, "supplier_name": "Supplier B"},
        ]
        mock_product_repo.get_reorder_candidates.return_value = (mock_products, 2)

        # Act
        with app.app_context():
            products, total = ReplenishmentService.get_reorder_candidates()

        # Assert
        assert total == 2
        assert len(products) == 2
        mock_product_repo.get_reorder_candidates.assert_called_once_with(
            warehouse="", category="", limit=100, offset=0
        )

    def test_get_reorder_candidates_with_filters(self, app, mock_product_repo):
        """Filters (warehouse, category) are passed through."""
        mock_product_repo.get_reorder_candidates.return_value = ([], 0)

        with app.app_context():
            ReplenishmentService.get_reorder_candidates(
                warehouse="WH-Pune", category="Electronics", limit=50, offset=10
            )

        mock_product_repo.get_reorder_candidates.assert_called_once_with(
            warehouse="WH-Pune", category="Electronics", limit=50, offset=10
        )

    def test_get_reorder_candidates_empty_result(self, app, mock_product_repo):
        """Empty result handled correctly."""
        mock_product_repo.get_reorder_candidates.return_value = ([], 0)

        with app.app_context():
            products, total = ReplenishmentService.get_reorder_candidates()

        assert products == []
        assert total == 0


class TestCalculateReplenishmentQty:
    """Tests for calculate_replenishment_qty method."""

    def test_basic_eoq_plus_deficit(self):
        """Basic EOQ + deficit calculation."""
        product = {
            "current_stock": 5,
            "reorder_point": 20,
            "on_order": 0,
            "demand_rate": 100,
            "ordering_cost": 50,
            "holding_cost": 2,
            "lead_days": 7,
        }

        result = ReplenishmentService.calculate_replenishment_qty(product)

        # deficit = 20 - (5 + 0) = 15
        # EOQ = sqrt(2 * 100 * 50 / 2) = sqrt(5000) ≈ 70.71 -> 71
        # suggested = max(71, 15) = 71
        assert result["deficit"] == 15
        assert result["eoq"] == 71
        assert result["suggested_qty"] == 71

    def test_no_deficit_returns_none(self):
        """No deficit returns None."""
        product = {
            "current_stock": 25,
            "reorder_point": 20,
            "on_order": 5,
            "demand_rate": 100,
            "ordering_cost": 50,
            "holding_cost": 2,
        }

        result = ReplenishmentService.calculate_replenishment_qty(product)

        # current_stock + on_order = 25 > reorder_point (20)
        # deficit = max(0, 20 - 30) = 0
        assert result is None

    def test_eoq_smaller_than_deficit(self):
        """EOQ smaller than deficit -> suggested = deficit."""
        product = {
            "current_stock": 0,
            "reorder_point": 100,
            "on_order": 0,
            "demand_rate": 100,
            "ordering_cost": 10,
            "holding_cost": 10,
        }

        result = ReplenishmentService.calculate_replenishment_qty(product)

        # deficit = 100 - 0 = 100
        # EOQ = sqrt(2 * 100 * 10 / 10) = sqrt(200) ≈ 14
        # suggested = max(14, 100) = 100
        assert result["deficit"] == 100
        assert result["eoq"] == 14
        assert result["suggested_qty"] == 100

    def test_eoq_larger_than_deficit(self):
        """EOQ larger than deficit -> suggested = EOQ."""
        product = {
            "current_stock": 5,
            "reorder_point": 20,
            "on_order": 0,
            "demand_rate": 1000,
            "ordering_cost": 100,
            "holding_cost": 1,
        }

        result = ReplenishmentService.calculate_replenishment_qty(product)

        # deficit = 20 - 5 = 15
        # EOQ = sqrt(2 * 1000 * 100 / 1) = sqrt(200000) ≈ 447
        # suggested = max(447, 15) = 447
        assert result["deficit"] == 15
        assert result["eoq"] == 447
        assert result["suggested_qty"] == 447

    def test_zero_demand_returns_none(self):
        """Zero demand returns None."""
        product = {"demand_rate": 0, "reorder_point": 10, "current_stock": 0, "on_order": 0}

        result = ReplenishmentService.calculate_replenishment_qty(product)

        assert result is None

    def test_zero_holding_cost_returns_none(self):
        """Zero holding cost returns None."""
        product = {"holding_cost": 0, "demand_rate": 100, "reorder_point": 10}

        result = ReplenishmentService.calculate_replenishment_qty(product)

        assert result is None

    def test_negative_ordering_cost_returns_none(self):
        """Negative ordering cost returns None."""
        product = {"ordering_cost": -10, "demand_rate": 100, "reorder_point": 10}

        result = ReplenishmentService.calculate_replenishment_qty(product)

        assert result is None


class TestDaysOfCover:
    """Days-of-cover uses the annual demand rate stored on products."""

    def test_annual_demand_converted_to_days(self):
        # 50 units on hand at 3,650 units/year = 5 days.
        assert days_of_cover(50, 3650) == 5.0

    def test_no_demand_returns_none(self):
        assert days_of_cover(50, 0) is None
        assert days_of_cover(50, None) is None

    def test_invalid_values_return_none(self):
        assert days_of_cover("bad", 100) is None


class TestCreateDraftPOFromReplenishment:
    """Integration tests against inventory_db_test (real procedures)."""

    @staticmethod
    def _pick_product(app):
        """First product with a supplier and no existing draft PO."""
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

    @staticmethod
    def _admin_id(app):
        with app.app_context():
            with get_cursor() as cur:
                cur.execute("SELECT id FROM users WHERE username = 'admin'")
                return cur.fetchone()["id"]

    def test_create_draft_po_persists_notes_in_audit(self, app):
        """Created PO is a draft and its notes land in the audit detail."""
        product_id = self._pick_product(app)
        if product_id is None:
            pytest.skip("no product with supplier available")
        user_id = self._admin_id(app)

        with app.app_context():
            po_id = ReplenishmentService.create_draft_po_from_replenishment(
                product_id=product_id, quantity=50, user_id=user_id,
                notes="Replenishment test",
            )

        try:
            assert isinstance(po_id, int) and po_id > 0
            with app.app_context():
                with get_cursor() as cur:
                    cur.execute(
                        "SELECT status, quantity FROM purchase_orders WHERE id = %s",
                        (po_id,),
                    )
                    po = cur.fetchone()
                    assert po["status"] == "draft"
                    assert po["quantity"] == 50
                    cur.execute(
                        "SELECT detail FROM audit_log "
                        "WHERE action = 'user.replenishment_draft_po' AND target_id = %s "
                        "ORDER BY id DESC LIMIT 1",
                        (po_id,),
                    )
                    audit = cur.fetchone()
                    assert audit["detail"]["notes"] == "Replenishment test"
        finally:
            with app.app_context():
                with get_cursor(commit=True) as cur:
                    cur.execute("DELETE FROM purchase_orders WHERE id = %s", (po_id,))

    def test_duplicate_draft_po_rejected(self, app):
        """A second draft PO for the same product is refused."""
        product_id = self._pick_product(app)
        if product_id is None:
            pytest.skip("no product with supplier available")
        user_id = self._admin_id(app)

        with app.app_context():
            po_id = ReplenishmentService.create_draft_po_from_replenishment(
                product_id=product_id, quantity=10, user_id=user_id,
            )
        try:
            with app.app_context():
                with pytest.raises(ValueError, match="Draft PO already exists"):
                    ReplenishmentService.create_draft_po_from_replenishment(
                        product_id=product_id, quantity=10, user_id=user_id,
                    )
        finally:
            with app.app_context():
                with get_cursor(commit=True) as cur:
                    cur.execute("DELETE FROM purchase_orders WHERE id = %s", (po_id,))

    def test_product_not_found(self, app):
        """Unknown product raises ValueError."""
        with app.app_context():
            with pytest.raises(ValueError, match="not found"):
                ReplenishmentService.create_draft_po_from_replenishment(
                    product_id=999999, quantity=50,
                    user_id=self._admin_id(app),
                )

    def test_non_positive_quantity_rejected(self, app):
        """Validation happens before any DB write."""
        with app.app_context():
            with pytest.raises(ValueError, match="Quantity must be positive"):
                ReplenishmentService.create_draft_po_from_replenishment(
                    product_id=1, quantity=0,
                    user_id=self._admin_id(app),
                )


class TestGetReplenishmentDashboardData:
    """Tests for get_replenishment_dashboard_data method."""

    @pytest.fixture
    def mock_product_repo(self):
        with patch('app.services.replenishment_service.ProductRepository') as mock:
            yield mock

    def test_dashboard_data_structure(self, app, mock_product_repo):
        """Dashboard data returns correct structure."""
        mock_products = [
            {"id": 1, "suggested_qty": 50, "eoq": 45, "deficit": 5, "unit_price": 100, "status": "critical"},
            {"id": 2, "suggested_qty": 100, "eoq": 90, "deficit": 10, "unit_price": 200, "status": "warning"},
        ]
        # The service calls get_reorder_candidates, not get_replenishment_candidates
        from app.services.replenishment_service import ReplenishmentService
        with patch.object(ReplenishmentService, 'get_reorder_candidates', return_value=(mock_products, 2)):
            with app.app_context():
                result = ReplenishmentService.get_replenishment_dashboard_data()

        assert "products" in result
        assert "total" in result
        assert "summary" in result
        assert result["total"] == 2
        assert result["summary"]["needing_reorder"] == 2
        assert result["summary"]["total_suggested_value"] >= 0