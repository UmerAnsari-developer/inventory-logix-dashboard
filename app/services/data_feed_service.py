"""Data feed service for generating synthetic inventory movements.

Provides a configurable, safe data feed that generates realistic IN/OUT movements
while respecting stock constraints and database integrity. Features circuit breakers,
dry-run mode, and structured logging for operational visibility.
"""
from __future__ import annotations

import json
import logging
import os
import random
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from ..repositories import ProductRepository
from ..services.movement_service import MovementService, MovementError
from ..repositories.audit_repo import AuditRepository
from ..services.notification_service import notify_movement

LOGGER = logging.getLogger(__name__)


@dataclass
class CircuitBreaker:
    """Circuit breaker that trips on excessive errors or constraint violations.

    Tracks consecutive failures and error rates. Trips when:
    - Stock violations (negative stock attempts) exceed threshold
    - FK violations (invalid product_ids) exceed threshold
    - Overall error rate exceeds 1%
    """
    stock_violations: int = 0
    fk_violations: int = 0
    total_errors: int = 0
    total_attempts: int = 0
    tripped: bool = False
    trip_reason: str | None = None

    # Thresholds
    MAX_STOCK_VIOLATIONS: int = 5
    MAX_FK_VIOLATIONS: int = 3
    MAX_ERROR_RATE: float = 0.01  # 1%

    def record_attempt(self, success: bool, error_type: str | None = None) -> None:
        """Record a movement attempt outcome."""
        self.total_attempts += 1
        if not success:
            self.total_errors += 1
            if error_type == "stock":
                self.stock_violations += 1
            elif error_type == "fk":
                self.fk_violations += 1

        self._check_trip()

    def _check_trip(self) -> None:
        """Evaluate trip conditions."""
        if self.tripped:
            return

        # Check stock violation threshold
        if self.stock_violations >= self.MAX_STOCK_VIOLATIONS:
            self.tripped = True
            self.trip_reason = f"stock_violations >= {self.MAX_STOCK_VIOLATIONS}"
            return

        # Check FK violation threshold
        if self.fk_violations >= self.MAX_FK_VIOLATIONS:
            self.tripped = True
            self.trip_reason = f"fk_violations >= {self.MAX_FK_VIOLATIONS}"
            return

        # Check error rate (minimum 10 attempts before rate evaluation)
        if self.total_attempts >= 10:
            error_rate = self.total_errors / self.total_attempts
            if error_rate > self.MAX_ERROR_RATE:
                self.tripped = True
                self.trip_reason = f"error_rate {error_rate:.2%} > {self.MAX_ERROR_RATE:.2%}"

    def should_continue(self) -> bool:
        """Return False if circuit breaker has tripped."""
        return not self.tripped

    def get_state(self) -> dict:
        """Return current circuit breaker state for logging."""
        error_rate = (
            self.total_errors / self.total_attempts
            if self.total_attempts > 0 else 0.0
        )
        return {
            "tripped": self.tripped,
            "trip_reason": self.trip_reason,
            "stock_violations": self.stock_violations,
            "fk_violations": self.fk_violations,
            "total_errors": self.total_errors,
            "total_attempts": self.total_attempts,
            "error_rate": round(error_rate, 4),
        }


@dataclass
class DataFeedConfig:
    """Configuration loaded from environment variables."""
    enabled: bool
    chunk_size: int
    max_per_product: int
    max_quantity: int
    max_total: int
    dry_run: bool
    run_id: str = field(default_factory=lambda: f"df_{int(time.time() * 1000)}")

    @classmethod
    def from_env(cls) -> DataFeedConfig:
        """Load configuration from environment variables."""
        return cls(
            enabled=os.environ.get("RUN_DATA_FEED", "").lower() in ("1", "true", "yes"),
            chunk_size=int(os.environ.get("DATA_FEED_CHUNK_SIZE", "50")),
            max_per_product=int(os.environ.get("DATA_FEED_MAX_PER_PRODUCT", "3")),
            max_quantity=int(os.environ.get("DATA_FEED_MAX_QUANTITY", "50")),
            max_total=int(os.environ.get("DATA_FEED_MAX_TOTAL", "100")),
            dry_run=(
                os.environ.get("DATA_FEED_DRY_RUN")
                or os.environ.get("DRY_RUN", "")
            ).lower() in ("1", "true", "yes"),
        )


class StructuredLogger:
    """Structured JSON logger for data feed runs."""

    def __init__(self, run_id: str):
        self.run_id = run_id
        self.start_time = time.time()
        self.metrics: dict[str, Any] = {
            "run_id": run_id,
            "started_at": datetime.now(timezone.utc).isoformat(),
            "movements_generated": 0,
            "movements_committed": 0,
            "movements_skipped": 0,
            "products_processed": 0,
            "errors": [],
            "circuit_breaker": None,
        }

    def log_event(self, level: str, event: str, **kwargs: Any) -> None:
        """Log a structured event."""
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "run_id": self.run_id,
            "level": level,
            "event": event,
            **kwargs,
        }
        # Log as JSON for structured parsing
        LOGGER.log(getattr(logging, level.upper()), json.dumps(log_entry))

    def record_movement(self, committed: bool = True, skipped: bool = False) -> None:
        """Record a movement in metrics."""
        if committed:
            self.metrics["movements_committed"] += 1
        if skipped:
            self.metrics["movements_skipped"] += 1
        self.metrics["movements_generated"] += 1

    def record_product(self) -> None:
        """Record a processed product."""
        self.metrics["products_processed"] += 1

    def record_error(self, error: str, context: dict | None = None) -> None:
        """Record an error."""
        self.metrics["errors"].append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": error,
            "context": context or {},
        })

    def set_circuit_breaker(self, cb_state: dict) -> None:
        """Record circuit breaker state."""
        self.metrics["circuit_breaker"] = cb_state

    def finalize(self) -> dict:
        """Finalize metrics and return summary."""
        self.metrics["duration_seconds"] = round(time.time() - self.start_time, 3)
        self.metrics["completed_at"] = datetime.now(timezone.utc).isoformat()
        return self.metrics


class DataFeedService:
    """Service for generating synthetic inventory movements.

    Generates realistic IN/OUT movements for products with positive demand rates,
    respecting stock constraints and database integrity. All movements are recorded
    via MovementService.record() which enforces constraints through stored
    procedures. Audit logging and notifications are emitted per movement.

    Configuration via environment variables:
    - RUN_DATA_FEED: Enable data feed (1/true/yes)
    - DATA_FEED_CHUNK_SIZE: Batch size for product processing (default 50)
    - DATA_FEED_MAX_PER_PRODUCT: Max movements per product per run (default 3)
    - DATA_FEED_MAX_QUANTITY: Max quantity per movement (default 50)
    - DATA_FEED_MAX_TOTAL: Max total movements per run (default 100)
    - DATA_FEED_DRY_RUN: If true, no DB commits (falls back to DRY_RUN)
    """

    MOVEMENT_TYPES = ["IN", "OUT"]
    # Probability weights for movement types (favor IN for stock building)
    MOVEMENT_WEIGHTS = [0.6, 0.4]  # 60% IN, 40% OUT

    def __init__(self, config: DataFeedConfig | None = None):
        self.config = config or DataFeedConfig.from_env()
        self.circuit_breaker = CircuitBreaker()
        self.logger = StructuredLogger(self.config.run_id)
        self._lock = threading.Lock()
        self._total_generated = 0

    def run(self) -> dict:
        """Execute a data feed generation run.

        Returns a summary dict with:
        - generated: total movements generated
        - committed: movements committed to DB
        - skipped: movements skipped due to constraints
        - errors: list of errors encountered
        - circuit_breaker: circuit breaker state
        - duration_seconds: run duration
        """
        if not self.config.enabled:
            return self._build_summary(
                generated=0,
                committed=0,
                skipped=0,
                errors=["Data feed disabled (RUN_DATA_FEED not set)"],
            )

        self.logger.log_event("info", "data_feed_started", config={
            "chunk_size": self.config.chunk_size,
            "max_per_product": self.config.max_per_product,
            "max_quantity": self.config.max_quantity,
            "max_total": self.config.max_total,
            "dry_run": self.config.dry_run,
        })

        try:
            self._process_products()
        except Exception as e:
            self.logger.log_event("error", "data_feed_failed", error=str(e))
            self.logger.record_error(str(e))

        self.logger.set_circuit_breaker(self.circuit_breaker.get_state())
        summary = self.logger.finalize()
        self.logger.log_event("info", "data_feed_completed", **summary)
        return self._build_summary_from_metrics(summary)

    def _process_products(self) -> None:
        """Process products in chunks, generating movements for each."""
        offset = 0
        while self.circuit_breaker.should_continue() and self._total_generated < self.config.max_total:
            products, total = ProductRepository.list(
                search="", category="", status="", warehouse="",
                limit=self.config.chunk_size, offset=offset
            )

            if not products:
                break

            for product in products:
                if not self.circuit_breaker.should_continue():
                    self.logger.log_event("warning", "circuit_breaker_tripped",
                                          reason=self.circuit_breaker.trip_reason)
                    break

                if self._total_generated >= self.config.max_total:
                    self.logger.log_event("info", "max_total_reached",
                                          max_total=self.config.max_total)
                    break

                self._process_product(product)
                self.logger.record_product()

            offset += self.config.chunk_size
            if offset >= total:
                break

    def _process_product(self, product: dict) -> None:
        """Generate movements for a single product.

        Safety rules:
        - Skip products with demand_rate <= 0
        - Skip products with current_stock < 0
        - OUT quantity never exceeds current_stock
        - Max movements per product per run (configurable)
        """
        product_id = product.get("id")
        sku = product.get("sku", "unknown")
        demand_rate = product.get("demand_rate") or 0
        current_stock = product.get("current_stock") or 0

        # Safety filters
        if demand_rate <= 0:
            self.logger.log_event("debug", "product_skipped_no_demand",
                                  product_id=product_id, sku=sku)
            return

        if current_stock < 0:
            self.logger.log_event("debug", "product_skipped_negative_stock",
                                  product_id=product_id, sku=sku,
                                  current_stock=current_stock)
            return

        # Determine how many movements to generate for this product
        # Base on demand rate but capped
        max_movements = min(
            self.config.max_per_product,
            max(1, int(demand_rate / 10))  # ~1 movement per 10 units/day demand
        )

        movements_generated = 0
        for _ in range(max_movements):
            if not self.circuit_breaker.should_continue():
                break

            if self._total_generated >= self.config.max_total:
                break

            mtype = random.choices(self.MOVEMENT_TYPES, weights=self.MOVEMENT_WEIGHTS)[0]
            quantity = self._generate_safe_quantity(product, mtype)

            if quantity <= 0:
                continue

            success = self._record_movement(product, mtype, quantity)
            if success:
                movements_generated += 1
                self._total_generated += 1
                self.logger.record_movement(committed=not self.config.dry_run)
            else:
                self.logger.record_movement(committed=False, skipped=True)

            # Stop if we've hit the per-product limit
            if movements_generated >= self.config.max_per_product:
                break

        if movements_generated > 0:
            self.logger.log_event("info", "product_movements_generated",
                                  product_id=product_id, sku=sku,
                                  count=movements_generated)

    def _generate_safe_quantity(self, product: dict, mtype: str) -> int:
        """Generate a safe quantity that respects stock constraints.

        For OUT: quantity <= current_stock
        For IN: quantity <= max_quantity (configurable)
        """
        current_stock = product.get("current_stock") or 0
        max_qty = self.config.max_quantity

        if mtype == "OUT":
            if current_stock <= 0:
                return 0
            # Generate quantity between 1 and min(max_qty, current_stock)
            return random.randint(1, min(max_qty, current_stock))
        else:
            # IN movements: 1 to max_quantity
            return random.randint(1, max_qty)

    def _record_movement(self, product: dict, mtype: str, quantity: int) -> bool:
        """Record a movement via MovementService with audit and notification.

        Returns True if successful, False otherwise.
        """
        product_id = product["id"]
        sku = product.get("sku", "unknown")

        # In dry-run mode, simulate without actual DB commit
        if self.config.dry_run:
            self.logger.log_event("info", "dry_run_movement",
                                  product_id=product_id, sku=sku,
                                  type=mtype, quantity=quantity)
            self.circuit_breaker.record_attempt(success=True)
            return True

        try:
            # Use MovementService.record() which enforces constraints
            movement_id = MovementService.record(
                product_id=product_id,
                mtype=mtype,
                quantity=quantity,
                reference=f"data_feed:{self.config.run_id}",
                notes=f"Auto-generated {mtype} movement",
                user_id=None,  # System-generated
            )

            # Audit + notification (best-effort, same pattern as MovementService)
            try:
                AuditRepository.record(
                    user_id=None,
                    action="movement.record",
                    target_type="movement",
                    target_id=movement_id,
                    detail={
                        "product_id": product_id,
                        "sku": sku,
                        "type": mtype,
                        "quantity": quantity,
                        "source": "data_feed",
                        "run_id": self.config.run_id,
                    },
                )
            except Exception as audit_err:
                self.logger.record_error("audit_failed", {
                    "movement_id": movement_id,
                    "error": str(audit_err),
                })

            try:
                notify_movement(
                    sku=sku,
                    product_name=product.get("name", "Unknown"),
                    movement_type=mtype,
                    qty=quantity,
                    warehouse=product.get("warehouse", ""),
                )
            except Exception as notify_err:
                self.logger.record_error("notification_failed", {
                    "movement_id": movement_id,
                    "error": str(notify_err),
                })

            self.logger.log_event("info", "movement_recorded",
                                  product_id=product_id, sku=sku,
                                  type=mtype, quantity=quantity,
                                  movement_id=movement_id)

            self.circuit_breaker.record_attempt(success=True)
            return True

        except MovementError as e:
            # Classify error type for circuit breaker
            error_msg = str(e).lower()
            error_type = None
            if "stock" in error_msg or "negative" in error_msg:
                error_type = "stock"
            elif "not found" in error_msg or "invalid product" in error_msg:
                error_type = "fk"

            self.circuit_breaker.record_attempt(success=False, error_type=error_type)
            self.logger.record_error(str(e), {
                "product_id": product_id,
                "sku": sku,
                "type": mtype,
                "quantity": quantity,
            })
            self.logger.log_event("warning", "movement_failed",
                                  product_id=product_id, sku=sku,
                                  type=mtype, quantity=quantity,
                                  error=str(e))
            return False

        except Exception as e:
            # Unexpected errors
            self.circuit_breaker.record_attempt(success=False)
            self.logger.record_error(f"unexpected: {e}", {
                "product_id": product_id,
                "sku": sku,
                "type": mtype,
                "quantity": quantity,
            })
            self.logger.log_event("error", "movement_error",
                                  product_id=product_id, sku=sku,
                                  type=mtype, quantity=quantity,
                                  error=str(e))
            return False

    def _build_summary(self, generated: int, committed: int, skipped: int,
                       errors: list[str]) -> dict:
        """Build summary dict (for early returns)."""
        return {
            "success": len(errors) == 0,
            "generated": generated,
            "committed": committed,
            "skipped": skipped,
            "errors": errors,
            "circuit_breaker": self.circuit_breaker.get_state(),
            "run_id": self.config.run_id,
            "dry_run": self.config.dry_run,
        }

    def _build_summary_from_metrics(self, metrics: dict) -> dict:
        """Build summary from finalized metrics."""
        return {
            "success": metrics["circuit_breaker"]["tripped"] is False
                       and len(metrics["errors"]) == 0,
            "generated": metrics["movements_generated"],
            "committed": metrics["movements_committed"],
            "skipped": metrics["movements_skipped"],
            "errors": [e["error"] for e in metrics["errors"]],
            "circuit_breaker": metrics["circuit_breaker"],
            "run_id": metrics["run_id"],
            "duration_seconds": metrics["duration_seconds"],
            "dry_run": self.config.dry_run,
            "products_processed": metrics["products_processed"],
        }


def run_data_feed() -> dict:
    """Convenience function to run data feed from CLI or background job.

    Returns summary dict with run metrics.
    """
    service = DataFeedService()
    return service.run()


if __name__ == "__main__":
    # Allow running as standalone script for testing
    import sys
    result = run_data_feed()
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["success"] else 1)