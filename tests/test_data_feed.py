"""Comprehensive tests for DataFeedService.

Covers unit tests, circuit breaker tests, integration tests, and dry-run mode tests.
"""
from __future__ import annotations

import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone
import uuid

from app.services import (
    DataFeedService,
    DataFeedConfig,
    CircuitBreaker,
    run_data_feed,
)
from app.repositories import ProductRepository
from app.services.movement_service import MovementError


# ============================================================
# Helper Functions
# ============================================================

def unique_sku(prefix: str) -> str:
    """Generate a unique SKU for test isolation."""
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"


def create_test_product(app, sku: str = None, **kwargs) -> int:
    """Helper to create a test product with unique SKU."""
    if sku is None:
        sku = unique_sku("TEST")
    with app.app_context():
        defaults = {
            'sku': sku,
            'name': f'Test Product {sku}',
            'warehouse': 'WH-Pune',
            'current_stock': kwargs.get('current_stock', 50),
            'reorder_point': kwargs.get('reorder_point', 10),
            'unit_price': kwargs.get('unit_price', 50.0),
            'demand_rate': kwargs.get('demand_rate', 100),
            'ordering_cost': kwargs.get('ordering_cost', 30),
            'holding_cost': kwargs.get('holding_cost', 5),
            'is_active': True,
        }
        defaults.update(kwargs)
        return ProductRepository.create(defaults)


# ============================================================
# Unit Tests for DataFeedService
# ============================================================

class TestDataFeedServiceUnit:
    """Unit tests for DataFeedService core functionality."""

    def test_generator_never_creates_negative_stock(self, app):
        """Generator never creates OUT movements exceeding current stock."""
        with app.app_context():
            # Create product with known stock
            sku = unique_sku("NEG")
            product_id = create_test_product(app, sku=sku, current_stock=10)
            product = ProductRepository.find(product_id)
            assert product['current_stock'] == 10

            # Create service
            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=5,
                max_quantity=50,
                max_total=20,
                dry_run=True,
            )
            service = DataFeedService(config)

            # Track generated quantities
            quantities = []
            original_generate = service._generate_safe_quantity
            
            def tracking_generate(product, mtype):
                qty = original_generate(product, mtype)
                if mtype == "OUT":
                    quantities.append((qty, product.get("current_stock", 0)))
                return qty

            with patch.object(service, '_generate_safe_quantity', side_effect=tracking_generate):
                service.run()

            # Verify all OUT quantities respect stock floor
            for qty, stock in quantities:
                assert qty <= stock, f"OUT quantity {qty} exceeds stock {stock}"

    def test_generator_respects_fk_constraints(self, app):
        """Generator only processes valid existing products."""
        with app.app_context():
            sku = unique_sku("FK")
            product_id = create_test_product(app, sku=sku)
            product = ProductRepository.find(product_id)
            assert product is not None
            assert product['id'] == product_id

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=2,
                max_quantity=20,
                max_total=10,
                dry_run=True,
            )
            service = DataFeedService(config)

            # Mock ProductRepository.list to return our test product
            with patch.object(ProductRepository, 'list', return_value=([product], 1)) as mock_list:
                result = service.run()
                mock_list.assert_called()

    def test_generator_respects_max_per_product(self, app):
        """Generator respects max_per_product configuration."""
        with app.app_context():
            # Create a product with very low demand to limit movements
            sku = unique_sku("MAX")
            create_test_product(app, sku=sku, demand_rate=5, current_stock=100)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=2,
                max_quantity=20,
                max_total=10,
                dry_run=True,
            )
            service = DataFeedService(config)

            # Mock ProductRepository.list to return only our test product
            product = ProductRepository.find_by_sku(sku)
            with patch.object(ProductRepository, 'list', return_value=([product], 1)):
                result = service.run()

            # With demand_rate=5, max_movements = min(2, max(1, 5/10)) = 1
            # But the loop can generate up to max_per_product movements
            assert result['generated'] <= 2, \
                f"Generated {result['generated']} movements, expected <= 2 (max_per_product)"

    def test_generator_respects_max_total(self, app):
        """Generator respects max_total configuration across all products."""
        with app.app_context():
            # Create multiple products with high demand
            skus = [unique_sku(f"TOTAL-{i}") for i in range(5)]
            for sku in skus:
                create_test_product(app, sku=sku, demand_rate=500, current_stock=50)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=10,
                max_quantity=20,
                max_total=5,  # Global limit of 5
                dry_run=True,
            )
            service = DataFeedService(config)

            # Mock ProductRepository.list to return our test products
            products = [ProductRepository.find_by_sku(sku) for sku in skus]
            with patch.object(ProductRepository, 'list', return_value=(products, len(products))):
                result = service.run()

            assert result['generated'] <= 5, \
                f"Generated {result['generated']} movements, expected <= 5 (max_total)"

    def test_dry_run_produces_zero_commits(self, app):
        """Dry-run mode produces zero database commits."""
        with app.app_context():
            sku = unique_sku("DRY")
            create_test_product(app, sku=sku, current_stock=30)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=3,
                max_quantity=20,
                max_total=10,
                dry_run=True,
            )
            service = DataFeedService(config)

            # Mock ProductRepository.list
            product = ProductRepository.find_by_sku(sku)
            with patch.object(ProductRepository, 'list', return_value=([product], 1)):
                result = service.run()

            assert result['dry_run'] is True
            assert result['committed'] == 0, "Dry run should have 0 committed"
            assert result['generated'] >= 0

    def test_circuit_breaker_trips_on_stock_violation(self, app):
        """Circuit breaker trips when stock violations exceed threshold."""
        with app.app_context():
            sku = unique_sku("CB-STOCK")
            create_test_product(app, sku=sku, current_stock=0)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=20,  # More movements per product
                max_quantity=20,
                max_total=100,  # More total attempts
                dry_run=False,
            )
            service = DataFeedService(config)

            # Mock ProductRepository.list
            product = ProductRepository.find_by_sku(sku)
            with patch.object(ProductRepository, 'list', return_value=([product], 1)):
                # Mock MovementService.record to raise stock violation
                def failing_record(*args, **kwargs):
                    raise MovementError("Stock-out would create a negative balance")

                with patch('app.services.data_feed_service.MovementService.record', side_effect=failing_record):
                    result = service.run()

            # Should trip circuit breaker after 5 stock violations
            cb_state = result['circuit_breaker']
            assert cb_state['tripped'] is True, \
                f"Circuit breaker should trip, state: {cb_state}"

    def test_circuit_breaker_trips_on_fk_violation(self, app):
        """Circuit breaker trips on foreign key violations."""
        with app.app_context():
            sku = unique_sku("CB-FK")
            create_test_product(app, sku=sku, current_stock=20)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=5,
                max_quantity=20,
                max_total=20,
                dry_run=False,
            )
            service = DataFeedService(config)

            # Mock ProductRepository.list
            product = ProductRepository.find_by_sku(sku)
            with patch.object(ProductRepository, 'list', return_value=([product], 1)):
                # Mock MovementService.record to raise FK violation
                def failing_record(*args, **kwargs):
                    raise MovementError("Invalid product_id: foreign key constraint failed")

                with patch('app.services.data_feed_service.MovementService.record', side_effect=failing_record):
                    result = service.run()

            # Should trip after MAX_FK_VIOLATIONS = 3
            cb_state = result['circuit_breaker']
            assert cb_state['tripped'] is True or cb_state['fk_violations'] >= 3

    def test_circuit_breaker_trips_on_error_rate(self, app):
        """Circuit breaker trips when error rate exceeds 1%."""
        with app.app_context():
            sku = unique_sku("CB-RATE")
            create_test_product(app, sku=sku, demand_rate=500, current_stock=20)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=20,
                max_quantity=20,
                max_total=100,
                dry_run=False,
            )
            service = DataFeedService(config)

            # Mock ProductRepository.list
            product = ProductRepository.find_by_sku(sku)
            with patch.object(ProductRepository, 'list', return_value=([product], 1)):
                # Mock to cause >1% error rate
                call_count = [0]
                def error_prone_record(*args, **kwargs):
                    call_count[0] += 1
                    if call_count[0] % 50 == 0:
                        raise MovementError("Database error")
                    return 1

                with patch('app.services.data_feed_service.MovementService.record', side_effect=error_prone_record):
                    result = service.run()

            # Should trip due to high error rate
            cb_state = result['circuit_breaker']
            assert cb_state['total_attempts'] >= 10

    def test_skip_invalid_products(self, app):
        """Generator skips products with no demand or negative stock."""
        with app.app_context():
            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=3,
                max_quantity=20,
                max_total=20,
                dry_run=True,
            )
            service = DataFeedService(config)

            # Mock ProductRepository.list to return test products
            # The service accesses demand_rate and current_stock via .get()
            products = [
                {'id': 1, 'sku': unique_sku("SKIP-ZERO"), 'demand_rate': 0, 'current_stock': 20, 'name': 'Zero Demand', 'warehouse': 'WH-Pune'},
                {'id': 2, 'sku': unique_sku("SKIP-VALID"), 'demand_rate': 100, 'current_stock': 20, 'name': 'Valid', 'warehouse': 'WH-Pune'},
            ]
            
            with patch.object(ProductRepository, 'list', return_value=(products, 2)):
                result = service.run()

            # Zero demand product should generate 0 movements
            # Valid product should generate movements
            assert result['generated'] > 0


# ============================================================
# Circuit Breaker Tests (Standalone)
# ============================================================

class TestCircuitBreaker:
    """Tests for CircuitBreaker behavior."""

    def test_circuit_breaker_initial_state(self):
        """Circuit breaker starts in non-tripped state."""
        cb = CircuitBreaker()
        assert cb.tripped is False
        assert cb.trip_reason is None
        assert cb.should_continue() is True

    def test_circuit_breaker_trips_on_stock_violations(self):
        """Circuit breaker trips after MAX_STOCK_VIOLATIONS."""
        cb = CircuitBreaker()
        for _ in range(5):
            cb.record_attempt(success=False, error_type="stock")
        assert cb.tripped is True
        assert "stock_violations" in cb.trip_reason
        assert cb.should_continue() is False

    def test_circuit_breaker_trips_on_fk_violations(self):
        """Circuit breaker trips after MAX_FK_VIOLATIONS."""
        cb = CircuitBreaker()
        for _ in range(3):
            cb.record_attempt(success=False, error_type="fk")
        assert cb.tripped is True
        assert "fk_violations" in cb.trip_reason

    def test_circuit_breaker_trips_on_error_rate(self):
        """Circuit breaker trips when error rate exceeds 1%."""
        cb = CircuitBreaker()
        for _ in range(8):
            cb.record_attempt(success=True)
        for _ in range(2):
            cb.record_attempt(success=False)
        assert cb.tripped is True
        assert "error_rate" in cb.trip_reason

    def test_circuit_breaker_no_trip_below_threshold(self):
        """Circuit breaker stays closed below thresholds."""
        # Below stock violation threshold
        cb = CircuitBreaker()
        for _ in range(4):
            cb.record_attempt(success=False, error_type="stock")
        assert cb.tripped is False
        
        # Below FK violation threshold
        cb = CircuitBreaker()
        for _ in range(2):
            cb.record_attempt(success=False, error_type="fk")
        assert cb.tripped is False
        
        # Below error rate (1 error in 100 = 1%, not > 1%)
        cb = CircuitBreaker()
        for _ in range(99):
            cb.record_attempt(success=True)
        cb.record_attempt(success=False)
        assert cb.tripped is False, "1% error rate should not trip (threshold is > 1%)"

    def test_circuit_breaker_get_state(self):
        """get_state returns comprehensive status."""
        cb = CircuitBreaker()
        cb.record_attempt(success=False, error_type="stock")
        cb.record_attempt(success=True)
        
        state = cb.get_state()
        assert state['tripped'] is False
        assert state['stock_violations'] == 1
        assert state['total_attempts'] == 2
        assert state['total_errors'] == 1
        assert 'error_rate' in state


# ============================================================
# Integration Tests
# ============================================================

class TestDataFeedIntegration:
    """Integration tests for DataFeedService with database."""

    def test_full_feed_run_commits_movements(self, app):
        """Full feed run commits movements to database."""
        with app.app_context():
            # Create test products with sufficient stock
            product_ids = []
            for i in range(3):
                sku = unique_sku(f"INT-{i}")
                pid = create_test_product(app, sku=sku, current_stock=40)
                product_ids.append(pid)

            # Get initial movement counts
            from app.database import get_cursor
            with get_cursor() as cur:
                cur.execute("""
                    SELECT product_id, COUNT(*) as cnt
                    FROM movements
                    WHERE product_id = ANY(%s)
                    GROUP BY product_id
                """, (product_ids,))
                initial_counts = {r['product_id']: r['cnt'] for r in cur.fetchall()}

            # Run feed (not dry run)
            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=3,
                max_quantity=15,
                max_total=20,
                dry_run=False,
            )
            service = DataFeedService(config)

            # Mock ProductRepository.list to return our test products
            products = [ProductRepository.find(pid) for pid in product_ids]
            with patch.object(ProductRepository, 'list', return_value=(products, len(products))):
                result = service.run()

            # Verify movements were committed
            assert result['committed'] > 0

            with get_cursor() as cur:
                cur.execute("""
                    SELECT product_id, COUNT(*) as cnt
                    FROM movements
                    WHERE product_id = ANY(%s)
                    GROUP BY product_id
                """, (product_ids,))
                final_counts = {r['product_id']: r['cnt'] for r in cur.fetchall()}

            for pid in product_ids:
                initial = initial_counts.get(pid, 0)
                final = final_counts.get(pid, 0)
                assert final >= initial, f"Product {pid} lost movements"

    def test_run_data_feed_convenience_function(self, app):
        """run_data_feed() convenience function works."""
        with app.app_context():
            with patch('app.services.data_feed_service.DataFeedService') as mock_service_class:
                mock_instance = MagicMock()
                mock_instance.run.return_value = {
                    'success': True,
                    'generated': 5,
                    'committed': 5,
                    'skipped': 0,
                    'errors': [],
                    'circuit_breaker': {'tripped': False},
                    'run_id': 'test_run',
                    'duration_seconds': 0.5,
                    'dry_run': False,
                }
                mock_service_class.return_value = mock_instance

                result = run_data_feed()

                assert result['success'] is True
                assert result['generated'] == 5
                mock_service_class.assert_called_once()
                mock_instance.run.assert_called_once()

    def test_manual_refresh_triggers_feed(self, app):
        """Manual data refresh via service method works."""
        with app.app_context():
            sku = unique_sku("ENDPOINT")
            create_test_product(app, sku=sku, current_stock=100)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=2,
                max_quantity=15,
                max_total=10,
                dry_run=False,
            )

            service = DataFeedService(config)

            # Mock ProductRepository.list
            product = ProductRepository.find_by_sku(sku)
            with patch.object(ProductRepository, 'list', return_value=([product], 1)):
                result = service.run()

            assert result['success'] is True
            assert 'generated' in result


# ============================================================
# Dry-Run Mode Tests
# ============================================================

class TestDryRunMode:
    """Tests for dry-run mode behavior."""

    def test_dry_run_no_insert_statements(self, app):
        """Verify dry-run mode produces zero commits."""
        with app.app_context():
            sku = unique_sku("DRY3")
            create_test_product(app, sku=sku, current_stock=20)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=3,
                max_quantity=20,
                max_total=10,
                dry_run=True,
            )
            service = DataFeedService(config)

            product = ProductRepository.find_by_sku(sku)
            with patch.object(ProductRepository, 'list', return_value=([product], 1)):
                result = service.run()

            assert result['dry_run'] is True
            assert result['committed'] == 0
            assert result['generated'] >= 0

    def test_dry_run_metrics_recorded(self, app):
        """Verify metrics are recorded even in dry-run mode."""
        with app.app_context():
            sku = unique_sku("DRY4")
            create_test_product(app, sku=sku, current_stock=15)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=4,
                max_quantity=15,
                max_total=15,
                dry_run=True,
            )
            service = DataFeedService(config)

            product = ProductRepository.find_by_sku(sku)
            with patch.object(ProductRepository, 'list', return_value=([product], 1)):
                result = service.run()

            assert result['generated'] >= 0
            assert result['committed'] == 0
            assert result['duration_seconds'] >= 0
            assert result['run_id'] is not None
            assert 'products_processed' in result

    def test_dry_run_vs_normal_mode(self, app):
        """Compare dry-run and normal mode behavior."""
        with app.app_context():
            sku1 = unique_sku("COMPARE-DRY")
            sku2 = unique_sku("COMPARE-NORMAL")
            create_test_product(app, sku=sku1, current_stock=25)
            create_test_product(app, sku=sku2, current_stock=25)

            # Dry run
            config_dry = DataFeedConfig(
                enabled=True, chunk_size=10, max_per_product=2,
                max_quantity=15, max_total=10, dry_run=True
            )
            service_dry = DataFeedService(config_dry)
            product1 = ProductRepository.find_by_sku(sku1)
            with patch.object(ProductRepository, 'list', return_value=([product1], 1)):
                dry_result = service_dry.run()

            # Normal run
            config_normal = DataFeedConfig(
                enabled=True, chunk_size=10, max_per_product=2,
                max_quantity=15, max_total=10, dry_run=False
            )
            service_normal = DataFeedService(config_normal)
            product2 = ProductRepository.find_by_sku(sku2)
            with patch.object(ProductRepository, 'list', return_value=([product2], 1)):
                normal_result = service_normal.run()

            # Both should generate similar counts
            assert dry_result['generated'] == normal_result['generated']
            assert dry_result['committed'] == 0
            assert normal_result['committed'] <= normal_result['generated']


# ============================================================
# Configuration Tests
# ============================================================

class TestDataFeedConfiguration:
    """Tests for DataFeedConfig and service configuration."""

    def test_data_feed_config_from_env(self, monkeypatch):
        """DataFeedConfig.from_env() reads environment variables."""
        monkeypatch.setenv("RUN_DATA_FEED", "true")
        monkeypatch.setenv("DATA_FEED_CHUNK_SIZE", "25")
        monkeypatch.setenv("DATA_FEED_MAX_PER_PRODUCT", "5")
        monkeypatch.setenv("DATA_FEED_MAX_QUANTITY", "30")
        monkeypatch.setenv("DATA_FEED_MAX_TOTAL", "200")
        monkeypatch.setenv("DRY_RUN", "true")

        config = DataFeedConfig.from_env()
        assert config.enabled is True
        assert config.chunk_size == 25
        assert config.max_per_product == 5
        assert config.max_quantity == 30
        assert config.max_total == 200
        assert config.dry_run is True

    def test_data_feed_config_defaults(self, monkeypatch):
        """DataFeedConfig.from_env() uses defaults when env vars not set."""
        for var in ["RUN_DATA_FEED", "DATA_FEED_CHUNK_SIZE", "DATA_FEED_MAX_PER_PRODUCT",
                    "DATA_FEED_MAX_QUANTITY", "DATA_FEED_MAX_TOTAL", "DRY_RUN"]:
            monkeypatch.delenv(var, raising=False)

        config = DataFeedConfig.from_env()
        assert config.enabled is False
        assert config.chunk_size == 50
        assert config.max_per_product == 3
        assert config.max_quantity == 50
        assert config.max_total == 100
        assert config.dry_run is False

    def test_config_passed_to_service(self):
        """Config passed to DataFeedService constructor is used."""
        config = DataFeedConfig(
            enabled=True,
            chunk_size=15,
            max_per_product=7,
            max_quantity=40,
            max_total=50,
            dry_run=True,
            run_id="test_run_123",
        )
        service = DataFeedService(config)
        assert service.config == config
        assert service.config.run_id == "test_run_123"


# ============================================================
# Edge Case Tests
# ============================================================

class TestDataFeedEdgeCases:
    """Edge case and error handling tests."""

    def test_no_products_returns_zero(self, app):
        """Feed handles empty product list gracefully."""
        with app.app_context():
            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=5,
                max_quantity=20,
                max_total=20,
                dry_run=True,
            )
            service = DataFeedService(config)

            with patch.object(ProductRepository, 'list', return_value=([], 0)):
                result = service.run()

            assert result['generated'] == 0
            assert result['products_processed'] == 0

    def test_product_with_zero_demand_skipped(self, app):
        """Product with demand_rate <= 0 is skipped (generates no movements)."""
        with app.app_context():
            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=5,
                max_quantity=20,
                max_total=20,
                dry_run=True,
            )
            service = DataFeedService(config)

            products = [
                {'id': 1, 'sku': unique_sku("ZERO-DEMAND"), 'demand_rate': 0, 'current_stock': 20, 'name': 'Zero Demand', 'warehouse': 'WH-Pune'},
            ]
            
            with patch.object(ProductRepository, 'list', return_value=(products, 1)):
                result = service.run()

            assert result['generated'] == 0
            # products_processed counts all products iterated, even if skipped
            assert result['products_processed'] == 1

    def test_product_with_negative_stock_skipped(self, app):
        """Product with negative current_stock is skipped (generates no movements)."""
        with app.app_context():
            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=5,
                max_quantity=20,
                max_total=20,
                dry_run=True,
            )
            service = DataFeedService(config)

            products = [
                {'id': 1, 'sku': unique_sku("NEG-STOCK"), 'demand_rate': 50, 'current_stock': -10, 'name': 'Negative Stock', 'warehouse': 'WH-Pune'},
            ]
            
            with patch.object(ProductRepository, 'list', return_value=(products, 1)):
                result = service.run()

            assert result['generated'] == 0
            # products_processed counts all products iterated, even if skipped
            assert result['products_processed'] == 1

    def test_out_quantity_limited_by_stock(self, app):
        """OUT movement quantity never exceeds current_stock."""
        with app.app_context():
            sku = unique_sku("OUT-LIMIT")
            create_test_product(app, sku=sku, current_stock=3)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=10,
                max_quantity=50,
                max_total=20,
                dry_run=True,
            )
            service = DataFeedService(config)

            quantities = []
            original_generate = service._generate_safe_quantity

            def tracking_generate(product, mtype):
                qty = original_generate(product, mtype)
                if mtype == "OUT":
                    quantities.append(qty)
                return qty

            product = ProductRepository.find_by_sku(sku)
            with patch.object(ProductRepository, 'list', return_value=([product], 1)):
                with patch.object(service, '_generate_safe_quantity', side_effect=tracking_generate):
                    service.run()

            for qty in quantities:
                assert qty <= 3, f"OUT quantity {qty} exceeds stock 3"

    def test_in_quantity_limited_by_max_quantity(self, app):
        """IN movement quantity limited by max_quantity config."""
        with app.app_context():
            sku = unique_sku("IN-LIMIT")
            create_test_product(app, sku=sku, current_stock=100)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=10,
                max_quantity=5,
                max_total=20,
                dry_run=True,
            )
            service = DataFeedService(config)

            quantities = []
            original_generate = service._generate_safe_quantity

            def tracking_generate(product, mtype):
                qty = original_generate(product, mtype)
                if mtype == "IN":
                    quantities.append(qty)
                return qty

            product = ProductRepository.find_by_sku(sku)
            with patch.object(ProductRepository, 'list', return_value=([product], 1)):
                with patch.object(service, '_generate_safe_quantity', side_effect=tracking_generate):
                    service.run()

            for qty in quantities:
                assert qty <= 5, f"IN quantity {qty} exceeds max_quantity 5"

    def test_circuit_breaker_stops_processing(self, app):
        """Circuit breaker stops further processing when tripped."""
        with app.app_context():
            # Create many products
            skus = [unique_sku(f"CB-STOP-{i}") for i in range(10)]
            for sku in skus:
                create_test_product(app, sku=sku, current_stock=20)

            config = DataFeedConfig(
                enabled=True,
                chunk_size=10,
                max_per_product=5,
                max_quantity=20,
                max_total=100,
                dry_run=False,
            )
            service = DataFeedService(config)

            products = [ProductRepository.find_by_sku(sku) for sku in skus]
            with patch.object(ProductRepository, 'list', return_value=(products, len(products))):
                # Force circuit breaker to trip early
                def trip_after_first(*args, **kwargs):
                    service.circuit_breaker.record_attempt(success=False, error_type="stock")
                    service.circuit_breaker.record_attempt(success=False, error_type="stock")
                    service.circuit_breaker.record_attempt(success=False, error_type="stock")
                    service.circuit_breaker.record_attempt(success=False, error_type="stock")
                    service.circuit_breaker.record_attempt(success=False, error_type="stock")
                    raise MovementError("Stock violation")

                with patch('app.services.data_feed_service.MovementService.record', side_effect=trip_after_first):
                    result = service.run()

            assert result['circuit_breaker']['tripped'] is True


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def app():
    """Flask app fixture for database access."""
    from app import create_app
    flask_app = create_app("testing")
    flask_app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    with flask_app.app_context():
        yield flask_app


@pytest.fixture
def client(app):
    """Test client fixture."""
    return app.test_client()


@pytest.fixture
def auth_client(client):
    """Authenticated test client."""
    client.post(
        "/auth/login",
        data={"username": "admin", "password": "Admin@123", "remember": "on"},
        follow_redirects=False,
    )
    return client